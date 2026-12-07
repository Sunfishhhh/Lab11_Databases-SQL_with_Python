import sqlite3
from pathlib import Path

DB = Path(__file__).with_name('enrollment.db')
NAMES = ['Anna Reyes','Carlos Dela Cruz','Mika Santos','Suatin, John Paolo','Lara Garcia','Miguel Flores','Sofia Ramos','Daniel Cruz','Paolo Lim','Julia Torres']
COURSES = ['Programming','Calculus','Chemistry','Engineering Drawing','Physics']

def initialize(conn):
    conn.execute('PRAGMA foreign_keys = ON')
    conn.executescript('''CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY, full_name TEXT NOT NULL UNIQUE);
    CREATE TABLE IF NOT EXISTS courses(id INTEGER PRIMARY KEY, title TEXT NOT NULL UNIQUE);
    CREATE TABLE IF NOT EXISTS enrollments(student_id INTEGER REFERENCES students(id), course_id INTEGER REFERENCES courses(id), PRIMARY KEY(student_id,course_id));''')
    conn.executemany('INSERT OR IGNORE INTO students VALUES (?,?)', enumerate(NAMES,1))
    conn.executemany('INSERT OR IGNORE INTO courses VALUES (?,?)', enumerate(COURSES,1))
    conn.executemany('INSERT OR IGNORE INTO enrollments VALUES (?,?)', [(i,(i-1)%5+1) for i in range(1,11)]+[(i,i%5+1) for i in range(1,6)])
    conn.commit()

def register(conn, name):
    if not name.strip(): raise ValueError('Name is required.')
    try:
        cur = conn.execute('INSERT INTO students(full_name) VALUES (?)',(name.strip(),))
        conn.commit()
        return f'Student registered. ID: {cur.lastrowid}'
    except sqlite3.IntegrityError:
        conn.rollback(); return 'Warning: student already exists.'

def enroll(conn, sid, cid):
    if not conn.execute('SELECT 1 FROM students WHERE id=?',(sid,)).fetchone() or not conn.execute('SELECT 1 FROM courses WHERE id=?',(cid,)).fetchone():
        return 'Invalid student or course ID.'
    try:
        conn.execute('INSERT INTO enrollments VALUES (?,?)',(sid,cid)); conn.commit()
        return 'Enrollment successful.'
    except sqlite3.IntegrityError:
        conn.rollback(); return 'Warning: student is already enrolled in this course.'

def student_courses(conn,sid):
    return conn.execute('SELECT c.title FROM courses c JOIN enrollments e ON c.id=e.course_id WHERE e.student_id=? ORDER BY c.id',(sid,)).fetchall()

def course_students(conn,cid):
    return conn.execute('SELECT s.full_name FROM students s JOIN enrollments e ON s.id=e.student_id WHERE e.course_id=? ORDER BY s.id',(cid,)).fetchall()

def show(rows):
    for row in rows: print(*row, sep=' | ')
    if not rows: print('No records found.')

def demo():
    with sqlite3.connect(':memory:') as conn:
        initialize(conn)
        for table in ('students','courses','enrollments'):
            print(table.title()+':',conn.execute('SELECT COUNT(*) FROM '+table).fetchone()[0])
        print('Enroll student 4 in course 4:',enroll(conn,4,4))
        print('Enroll student 4 in course 1:',enroll(conn,4,1))
        print('Courses for Suatin, John Paolo:'); show(student_courses(conn,4))
        print('Students in Programming:'); show(course_students(conn,1))
        print(register(conn,'Alex Mendoza'))
        assert conn.execute('SELECT COUNT(*) FROM enrollments').fetchone()[0]==16
        assert len(student_courses(conn,4))==3

def main():
    conn=sqlite3.connect(DB)
    try:
        initialize(conn)
        while True:
            print('\n1. Register student  2. Enroll  3. Student courses  4. Course students  5. List students/courses  0. Exit')
            choice=input('Choice: ')
            try:
                if choice=='0': break
                if choice=='1': print(register(conn,input('Full name: ')))
                elif choice=='2': print(enroll(conn,int(input('Student ID: ')),int(input('Course ID: '))))
                elif choice=='3': show(student_courses(conn,int(input('Student ID: '))))
                elif choice=='4': show(course_students(conn,int(input('Course ID: '))))
                elif choice=='5':
                    print('Students:'); show(conn.execute('SELECT * FROM students').fetchall())
                    print('Courses:'); show(conn.execute('SELECT * FROM courses').fetchall())
                else: print('Invalid choice.')
            except ValueError as e: print('Invalid input:',e)
    finally: conn.close()

if __name__=='__main__':
    import sys
    demo() if '--demo' in sys.argv else main()
