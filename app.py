from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import cv2
import face_recognition
import numpy as np
import base64
import os
import json
from datetime import datetime, date
from functools import wraps
from models.db import get_db_connection, init_db
from models.student import (
    get_all_students, get_student_by_id, add_student,
    delete_student, get_student_face_encodings
)
from models.attendance import (
    mark_attendance, get_attendance_by_date,
    get_attendance_by_student, get_attendance_summary,
    get_all_attendance
)

app = Flask(__name__)
app.secret_key = 'face_attendance_secret_key_2024'

UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ─── Auth ────────────────────────────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        if username == 'admin' and password == 'Password':
            session['logged_in'] = True
            session['username'] = username
            return redirect(url_for('dashboard'))
        flash('Invalid credentials. Try again.', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ─── Dashboard ───────────────────────────────────────────────────────────────

@app.route('/')
@login_required
def dashboard():
    today = date.today().strftime('%Y-%m-%d')
    conn = get_db_connection()
    total_students = conn.execute('SELECT COUNT(*) FROM students').fetchone()[0]
    today_present  = conn.execute(
        'SELECT COUNT(DISTINCT student_id) FROM attendance WHERE DATE(timestamp) = ?', (today,)
    ).fetchone()[0]
    total_records  = conn.execute('SELECT COUNT(*) FROM attendance').fetchone()[0]
    recent = conn.execute('''
        SELECT a.id, s.name, s.student_id, a.timestamp, a.status
        FROM attendance a JOIN students s ON a.student_id = s.id
        ORDER BY a.timestamp DESC LIMIT 10
    ''').fetchall()
    conn.close()
    return render_template('dashboard.html',
        total_students=total_students,
        today_present=today_present,
        total_records=total_records,
        recent_attendance=recent,
        today=today
    )


# ─── Students ────────────────────────────────────────────────────────────────

@app.route('/students')
@login_required
def students():
    all_students = get_all_students()
    return render_template('students.html', students=all_students)


@app.route('/students/add', methods=['GET', 'POST'])
@login_required
def add_student_route():
    if request.method == 'POST':
        name       = request.form.get('name', '').strip()
        student_id = request.form.get('student_id', '').strip()
        email      = request.form.get('email', '').strip()
        course     = request.form.get('course', '').strip()
        face_image = request.form.get('face_image', '')

        if not name or not student_id:
            flash('Name and Student ID are required.', 'danger')
            return render_template('add_student.html')

        encoding = None
        photo_path = None

        if face_image:
            try:
                img_data = base64.b64decode(face_image.split(',')[1])
                np_arr   = np.frombuffer(img_data, np.uint8)
                img      = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
                rgb      = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                locs     = face_recognition.face_locations(rgb)
                if locs:
                    enc      = face_recognition.face_encodings(rgb, locs)[0]
                    encoding = json.dumps(enc.tolist())
                    photo_path = f'static/uploads/{student_id}_{datetime.now().strftime("%Y%m%d%H%M%S")}.jpg'
                    cv2.imwrite(photo_path, img)
                else:
                    flash('No face detected. Please retake the photo.', 'warning')
                    return render_template('add_student.html')
            except Exception as e:
                flash(f'Error processing image: {e}', 'danger')
                return render_template('add_student.html')

        add_student(name, student_id, email, course, encoding, photo_path)
        flash(f'Student "{name}" added successfully!', 'success')
        return redirect(url_for('students'))

    return render_template('add_student.html')


@app.route('/students/delete/<int:sid>', methods=['POST'])
@login_required
def delete_student_route(sid):
    student = get_student_by_id(sid)
    if student and student['photo_path'] and os.path.exists(student['photo_path']):
        os.remove(student['photo_path'])
    delete_student(sid)
    flash('Student deleted.', 'success')
    return redirect(url_for('students'))


@app.route('/students/<int:sid>')
@login_required
def student_detail(sid):
    student = get_student_by_id(sid)
    if not student:
        flash('Student not found.', 'danger')
        return redirect(url_for('students'))
    records = get_attendance_by_student(sid)
    return render_template('student_detail.html', student=student, records=records)


# ─── Attendance / Recognition ─────────────────────────────────────────────────

@app.route('/attendance')
@login_required
def attendance():
    today     = date.today().strftime('%Y-%m-%d')
    sel_date  = request.args.get('date', today)
    records   = get_attendance_by_date(sel_date)
    summary   = get_attendance_summary()
    return render_template('attendance.html',
        records=records, selected_date=sel_date, summary=summary)


@app.route('/attendance/all')
@login_required
def all_attendance():
    records = get_all_attendance()
    return render_template('all_attendance.html', records=records)


@app.route('/take_attendance')
@login_required
def take_attendance():
    return render_template('take_attendance.html')


@app.route('/api/recognize', methods=['POST'])
@login_required
def recognize_face():
    data       = request.get_json()
    image_data = data.get('image', '')
    if not image_data:
        return jsonify({'success': False, 'message': 'No image provided'})

    try:
        img_bytes = base64.b64decode(image_data.split(',')[1])
        np_arr    = np.frombuffer(img_bytes, np.uint8)
        img       = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        rgb       = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        locs = face_recognition.face_locations(rgb)
        if not locs:
            return jsonify({'success': False, 'message': 'No face detected'})

        enc_unknown = face_recognition.face_encodings(rgb, locs)[0]

        # Load all known encodings
        known = get_student_face_encodings()
        if not known:
            return jsonify({'success': False, 'message': 'No registered students'})

        known_encs  = [np.array(s['encoding']) for s in known]
        distances   = face_recognition.face_distance(known_encs, enc_unknown)
        best_idx    = int(np.argmin(distances))
        best_dist   = float(distances[best_idx])

        THRESHOLD = 0.5
        if best_dist > THRESHOLD:
            return jsonify({'success': False, 'message': f'Face not recognized (distance {best_dist:.2f})'})

        student = known[best_idx]
        today   = date.today().strftime('%Y-%m-%d')

        # Check duplicate
        conn = get_db_connection()
        exists = conn.execute(
            'SELECT id FROM attendance WHERE student_id = ? AND DATE(timestamp) = ?',
            (student['id'], today)
        ).fetchone()
        conn.close()

        if exists:
            return jsonify({
                'success': True,
                'already_marked': True,
                'message': f'{student["name"]} already marked present today',
                'student': {'name': student['name'], 'student_id': student['student_id'],
                            'course': student['course']}
            })

        mark_attendance(student['id'], 'Present')
        return jsonify({
            'success': True,
            'already_marked': False,
            'message': f'Attendance marked for {student["name"]}',
            'student': {'name': student['name'], 'student_id': student['student_id'],
                        'course': student['course']},
            'confidence': round((1 - best_dist) * 100, 1)
        })

    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {e}'})


@app.route('/api/students_count')
@login_required
def students_count():
    conn = get_db_connection()
    count = conn.execute('SELECT COUNT(*) FROM students').fetchone()[0]
    conn.close()
    return jsonify({'count': count})


# ─── Bootstrap ───────────────────────────────────────────────────────────────

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
