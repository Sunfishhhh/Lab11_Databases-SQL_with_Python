import sqlite3
from pathlib import Path
import argparse

QUERIES = [
"SELECT full_name, course FROM students WHERE year_level = (SELECT MAX(year_level) FROM students)",
"SELECT * FROM students WHERE course IN (SELECT course_code FROM courses WHERE description LIKE '%Engineering%')",
"SELECT course, COUNT(*) AS total FROM students GROUP BY course HAVING total > 1",
"SELECT *, CASE WHEN year_level >= 4 THEN 'Graduating' ELSE 'Regular' END AS status FROM students",
"SELECT s.full_name, c.description FROM students s LEFT JOIN courses c ON s.course = c.course_code",
"SELECT COUNT(*) FROM students WHERE full_name LIKE '% % %'",
"SELECT course, MAX(year_level) FROM students GROUP BY course ORDER BY MAX(year_level) DESC",
"SELECT * FROM students WHERE rowid % 2 = 0",
"SELECT full_name FROM students WHERE full_name GLOB '*e*e*'",
"SELECT full_name, course FROM students WHERE NOT EXISTS (SELECT 1 FROM courses WHERE course_code = students.course)",
"SELECT course, COUNT(*), AVG(year_level) FROM students GROUP BY course",
"SELECT full_name, SUBSTR(full_name, 1, 1) AS initial FROM students",
"SELECT * FROM students WHERE full_name LIKE ? LIMIT 1",
"SELECT course, COUNT(*) FROM students GROUP BY course ORDER BY COUNT(*) DESC LIMIT 1",
"SELECT DISTINCT course FROM students WHERE full_name LIKE '%a%' AND year_level BETWEEN 2 AND 4",
"SELECT * FROM students WHERE LENGTH(full_name) = (SELECT MAX(LENGTH(full_name)) FROM students)",
"SELECT COUNT(*) FROM students WHERE course = 'BS CE' AND year_level = (SELECT MIN(year_level) FROM students WHERE course = 'BS CE')",
"SELECT s.full_name, s.year_level, c.description FROM students s JOIN courses c ON s.course = c.course_code WHERE c.description LIKE '%Computer%'",
"SELECT * FROM unknown_table",
"SELECT course, COUNT(*) FROM students GROUP BY course HAVING COUNT(*) = (SELECT MAX(cnt) FROM (SELECT COUNT(*) AS cnt FROM students GROUP BY course))"
]

def setup(conn):
    # This is a dedicated lab database; reset to make results reproducible.
    conn.executescript('''DROP TABLE IF EXISTS students; DROP TABLE IF EXISTS courses;
    CREATE TABLE students (id INTEGER PRIMARY KEY AUTOINCREMENT, full_name TEXT NOT NULL, course TEXT NOT NULL, year_level INTEGER NOT NULL);
    CREATE TABLE courses (course_code TEXT PRIMARY KEY, description TEXT NOT NULL);''')
    conn.executemany('INSERT INTO students (full_name, course, year_level) VALUES (?, ?, ?)', [
        ('Anna Reyes','BS ECE',4), ('Carlos Dela Cruz','BS EE',2), ('Mika Santos','BS CE',2), ('Suatin, John Paolo','BS ECE',1)])
    conn.executemany('INSERT INTO courses VALUES (?, ?)', [('BS ECE','Electronics and Communications Engineering'), ('BS EE','Electrical Engineering'), ('BS COE','Computer Engineering'), ('BS CE','Civil Engineering')])
    conn.commit()

def run(conn, keyword):
    cursor = conn.cursor()
    results = []
    for i, sql in enumerate(QUERIES, 1):
        try:
            cursor.execute(sql, ('%' + keyword + '%',) if i == 13 else ())
            result = repr(cursor.fetchone() if i in (6,13) else cursor.fetchall())
        except Exception as e:
            if i != 19:
                raise
            result = 'Error: ' + str(e)
        results.append(result)
    return results

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--keyword', default=None)
    args = parser.parse_args()
    conn = sqlite3.connect(Path(__file__).with_name('students.db'))
    try:
        setup(conn)
        keyword = args.keyword if args.keyword is not None else input('Enter keyword: ')
        for i, result in enumerate(run(conn, keyword), 1):
            print(f'{i}. {result}')
    finally:
        conn.close()
