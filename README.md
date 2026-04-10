# 🎓 FaceAttend — Face Recognition Attendance System

A full-stack web application that uses **real-time face recognition** to automatically mark student attendance. Built with Python, Flask, OpenCV, face_recognition, and SQLite (MySQL-compatible).

---

## 📸 Features

- **Face Recognition** — Identify students via webcam using `face_recognition` + `OpenCV`
- **Auto-scan mode** — Continuously scans every 3 seconds for hands-free attendance
- **Student Management** — Register students with face capture directly in the browser
- **Attendance Reports** — View records by date, by student, or full history
- **Admin Login** — Secured dashboard (username: `admin` / password: `Password`)
- **Responsive UI** — Dark-themed modern interface with sidebar navigation

---

## 🗂️ Project Structure

```
face_attendance/
├── app.py                  # Main Flask application & routes
├── requirements.txt        # Python dependencies
├── attendance.db           # SQLite database (auto-created on first run)
│
├── models/
│   ├── db.py               # Database connection & schema initialisation
│   ├── student.py          # Student CRUD operations
│   └── attendance.py       # Attendance CRUD operations
│
├── templates/
│   ├── base.html           # Base layout with sidebar
│   ├── login.html          # Login page
│   ├── dashboard.html      # Home dashboard with stats
│   ├── take_attendance.html # Live webcam recognition page
│   ├── students.html       # Student list
│   ├── add_student.html    # Add student with face capture
│   ├── student_detail.html # Individual student profile & history
│   ├── attendance.html     # Daily attendance view
│   └── all_attendance.html # All records with search
│
└── static/
    ├── css/style.css       # Full dark-theme stylesheet
    ├── js/main.js          # Utility scripts
    └── uploads/            # Student face photos (auto-created)
```

---

## ⚙️ Installation

### Prerequisites

- Python 3.8+
- pip
- A webcam
- CMake (required by `dlib` for face_recognition)
- Visual C++ Build Tools (Windows) or build-essential (Linux/macOS)

---

### 1. Clone / Download the project

```bash
git clone https://github.com/yourname/face-attendance.git
cd face-attendance
```

---

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

---

### 3. Install CMake and dlib (required before face_recognition)

**Windows:**
```bash
pip install cmake
pip install dlib
```

**Ubuntu / Debian:**
```bash
sudo apt-get update
sudo apt-get install -y cmake build-essential libopenblas-dev liblapack-dev
pip install dlib
```

**macOS:**
```bash
brew install cmake
pip install dlib
```

---

### 4. Install Python dependencies

```bash
pip install -r requirements.txt
```

---

### 5. Run the application

```bash
python app.py
```

Then open your browser and go to:

```
http://localhost:5000
```

---

## 🔐 Login Credentials

| Field    | Value      |
|----------|------------|
| Username | `admin`    |
| Password | `Password` |

---

## 🗄️ Database

The system uses **SQLite** by default (`attendance.db`), which is created automatically on first run.

### Switching to MySQL

To use MySQL instead of SQLite:

1. Install the MySQL connector:
   ```bash
   pip install mysql-connector-python
   ```

2. Update `models/db.py` — replace the SQLite connection with:
   ```python
   import mysql.connector

   def get_db_connection():
       return mysql.connector.connect(
           host='localhost',
           user='your_user',
           password='your_password',
           database='face_attendance'
       )
   ```

3. Create the MySQL database and tables:
   ```sql
   CREATE DATABASE face_attendance;
   USE face_attendance;

   CREATE TABLE students (
       id            INT AUTO_INCREMENT PRIMARY KEY,
       name          VARCHAR(150) NOT NULL,
       student_id    VARCHAR(50) NOT NULL UNIQUE,
       email         VARCHAR(150),
       course        VARCHAR(100),
       face_encoding LONGTEXT,
       photo_path    VARCHAR(255),
       created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
   );

   CREATE TABLE attendance (
       id          INT AUTO_INCREMENT PRIMARY KEY,
       student_id  INT NOT NULL,
       timestamp   DATETIME DEFAULT CURRENT_TIMESTAMP,
       status      VARCHAR(20) DEFAULT 'Present',
       FOREIGN KEY (student_id) REFERENCES students(id)
   );
   ```

---

## 🖥️ Usage Guide

### Registering a Student
1. Go to **Students → Add Student**
2. Fill in the student's name, ID, course, and email
3. Click **Start Camera** and position the student's face clearly
4. Click **Capture Face** — the system detects and saves the face encoding
5. Click **Save Student**

### Taking Attendance
1. Go to **Take Attendance**
2. Click **Start Camera**
3. Point the camera at a student's face and click **Identify & Mark Attendance**
4. Or enable **Auto-scan** to mark attendance every 3 seconds automatically

### Viewing Reports
- **Dashboard** — Today's attendance stats and recent logs
- **Attendance** — Filter records by date, view daily summaries
- **All Records** — Complete log with live search

---

## 🧠 How Face Recognition Works

1. When a student is registered, `face_recognition.face_encodings()` extracts a **128-dimensional vector** from their photo and stores it in the database.
2. During attendance, each captured frame is processed: face locations are found, then encoded.
3. The unknown encoding is compared to all stored encodings using **Euclidean distance**.
4. If the best match is below the threshold (`0.5`), the student is identified and marked present.

---

## 🛠️ Configuration

You can tweak these values in `app.py`:

| Setting              | Default | Description                                  |
|----------------------|---------|----------------------------------------------|
| `THRESHOLD`          | `0.5`   | Face match sensitivity (lower = stricter)    |
| Auto-scan interval   | `3000ms`| How often auto-scan fires (in JS)            |
| `app.secret_key`     | set     | Change for production deployments            |

---

## 📦 Dependencies

| Package           | Purpose                          |
|-------------------|----------------------------------|
| `Flask`           | Web framework                    |
| `opencv-python`   | Image capture and processing     |
| `face_recognition`| Face detection and encoding      |
| `numpy`           | Numerical operations             |
| `Pillow`          | Image utility support            |

---

## ⚠️ Troubleshooting

**Camera not working in browser**
- Make sure you're accessing via `http://localhost:5000` (not a remote IP without HTTPS)
- Grant camera permissions when the browser prompts

**`dlib` install fails**
- Ensure CMake and a C++ compiler are installed before running `pip install dlib`
- On Windows, install [Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)

**No face detected when registering**
- Ensure good lighting and that the face is clearly visible
- Avoid extreme angles; look directly at the camera

**Face not recognized during attendance**
- Re-register the student with better lighting
- Lower the `THRESHOLD` value slightly (e.g., `0.55`)

---

## 📄 License

MIT License. Free to use, modify, and distribute.

---

## 🙏 Acknowledgements

- [face_recognition](https://github.com/ageitgey/face_recognition) by Adam Geitgey
- [OpenCV](https://opencv.org/)
- [Flask](https://flask.palletsprojects.com/)
