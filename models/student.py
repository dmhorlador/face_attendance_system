import json
from models.db import get_db_connection


def get_all_students():
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM students ORDER BY name').fetchall()
    conn.close()
    return rows


def get_student_by_id(sid):
    conn = get_db_connection()
    row = conn.execute('SELECT * FROM students WHERE id = ?', (sid,)).fetchone()
    conn.close()
    return row


def add_student(name, student_id, email, course, face_encoding, photo_path):
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO students (name, student_id, email, course, face_encoding, photo_path) VALUES (?,?,?,?,?,?)',
        (name, student_id, email, course, face_encoding, photo_path)
    )
    conn.commit()
    conn.close()


def delete_student(sid):
    conn = get_db_connection()
    conn.execute('DELETE FROM attendance WHERE student_id = ?', (sid,))
    conn.execute('DELETE FROM students WHERE id = ?', (sid,))
    conn.commit()
    conn.close()


def get_student_face_encodings():
    conn = get_db_connection()
    rows = conn.execute(
        'SELECT id, name, student_id, course, face_encoding FROM students WHERE face_encoding IS NOT NULL'
    ).fetchall()
    conn.close()
    result = []
    for r in rows:
        result.append({
            'id': r['id'],
            'name': r['name'],
            'student_id': r['student_id'],
            'course': r['course'],
            'encoding': json.loads(r['face_encoding'])
        })
    return result
