import sqlite3
from pathlib import Path
from datetime import date
from enrollment_tracker import NAMES, show

DB=Path(__file__).with_name('attendance.db')

def initialize(conn):
    conn.execute('PRAGMA foreign_keys=ON')
    conn.executescript('''CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY, full_name TEXT NOT NULL UNIQUE);
    CREATE TABLE IF NOT EXISTS attendance(student_id INTEGER REFERENCES students(id), day TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('Present','Absent')), PRIMARY KEY(student_id,day));''')
    conn.executemany('INSERT OR IGNORE INTO students VALUES (?,?)',enumerate(NAMES,1)); conn.commit()

def lookup(conn,value):
    row=conn.execute('SELECT id FROM students WHERE id=? OR full_name=? COLLATE NOCASE',(value,value)).fetchone()
    if row is None: raise ValueError('Student not found.')
    return row[0]

def valid_day(day):
    parsed=date.fromisoformat(day)
    if parsed.isoformat()!=day: raise ValueError('Use YYYY-MM-DD.')
    return day

def mark(conn, student, day, status):
    sid=lookup(conn,student); valid_day(day); status=status.strip().title()
    if status not in ('Present','Absent'): raise ValueError('Use Present or Absent.')
    conn.execute('''INSERT INTO attendance VALUES (?,DATE(?),?) ON CONFLICT(student_id,day) DO UPDATE SET status=excluded.status''',(sid,day,status)); conn.commit()
    return 'Attendance saved.'

def report(conn, student=None, day=None):
    sql='SELECT s.full_name,a.day,a.status FROM attendance a JOIN students s ON a.student_id=s.id WHERE 1=1'
    params=[]
    if student is not None: sql+=' AND s.id=?'; params.append(lookup(conn,student))
    if day is not None: sql+=' AND a.day=DATE(?)'; params.append(valid_day(day))
    return conn.execute(sql+' ORDER BY a.day,s.id',params).fetchall()

def demo():
    with sqlite3.connect(':memory:') as conn:
        initialize(conn)
        for args in [('1','2026-12-01','Present'),('2','2026-12-01','Absent'),('Suatin, John Paolo','2026-12-01','Present'),('4','2026-12-02','Present')]: print(mark(conn,*args))
        print('Attendance on 2026-12-01:'); show(report(conn,day='2026-12-01'))
        print('Attendance for Suatin, John Paolo:'); show(report(conn,student='4'))
        assert len(report(conn,day='2026-12-01'))==3
        assert len(report(conn,student='4'))==2
        print('Update Carlos to Present:',mark(conn,'2','2026-12-01','Present'))
        assert report(conn,student='2')[0][2]=='Present'
        try: mark(conn,'4','2026-02-30','Present')
        except ValueError: print('Invalid date rejected.')
        assert len(report(conn))==4

def main():
    conn=sqlite3.connect(DB)
    try:
        initialize(conn)
        while True:
            print('\n1. Record attendance  2. Filter by student  3. Filter by date  4. All records  5. List students  0. Exit')
            choice=input('Choice: ')
            try:
                if choice=='0': break
                if choice=='1': print(mark(conn,input('Student name or ID: '),input('Date (YYYY-MM-DD): '),input('Present/Absent: ')))
                elif choice=='2': show(report(conn,student=input('Student name or ID: ')))
                elif choice=='3': show(report(conn,day=input('Date (YYYY-MM-DD): ')))
                elif choice=='4': show(report(conn))
                elif choice=='5': show(conn.execute('SELECT * FROM students').fetchall())
                else: print('Invalid choice.')
            except ValueError as e: print('Invalid input:',e)
    finally: conn.close()

if __name__=='__main__':
    import sys
    demo() if '--demo' in sys.argv else main()
