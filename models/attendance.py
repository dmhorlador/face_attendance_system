from models.db import get_db_connection


def mark_attendance(student_id, status='Present'):
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO attendance (student_id, status) VALUES (?, ?)',
        (student_id, status)
    )
    conn.commit()
    conn.close()


def get_attendance_by_date(date_str):
    conn = get_db_connection()
    rows = conn.execute('''
        SELECT a.id, s.name, s.student_id, s.course, a.timestamp, a.status, s.photo_path
        FROM attendance a
        JOIN students s ON a.student_id = s.id
        WHERE DATE(a.timestamp) = ?
        ORDER BY a.timestamp DESC
    ''', (date_str,)).fetchall()
    conn.close()
    return rows


def get_attendance_by_student(student_db_id):
    conn = get_db_connection()
    rows = conn.execute('''
        SELECT id, timestamp, status
        FROM attendance
        WHERE student_id = ?
        ORDER BY timestamp DESC
    ''', (student_db_id,)).fetchall()
    conn.close()
    return rows


def get_attendance_summary():
    conn = get_db_connection()
    rows = conn.execute('''
        SELECT s.name, s.student_id, s.course,
               COUNT(a.id) AS total_present
        FROM students s
        LEFT JOIN attendance a ON s.id = a.student_id
        GROUP BY s.id
        ORDER BY s.name
    ''').fetchall()
    conn.close()
    return rows


def get_all_attendance():
    conn = get_db_connection()
    rows = conn.execute('''
        SELECT a.id, s.name, s.student_id, s.course, a.timestamp, a.status
        FROM attendance a
        JOIN students s ON a.student_id = s.id
        ORDER BY a.timestamp DESC
    ''').fetchall()
    conn.close()
    return rows
