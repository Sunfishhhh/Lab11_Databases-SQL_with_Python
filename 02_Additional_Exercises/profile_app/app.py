import os
import sqlite3
import secrets
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash, abort, session
from flask_login import LoginManager, UserMixin, login_user, login_required, current_user, logout_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from profile_store import initialize, update_profile, MAX_BYTES

BASE=Path(__file__).resolve().parent

def create_app(test_config=None):
    app=Flask(__name__)
    app.config.update(SECRET_KEY=os.environ.get('SECRET_KEY') or secrets.token_hex(32), DATABASE=BASE/'profiles.db', UPLOAD_FOLDER=BASE/'static'/'uploads', MAX_CONTENT_LENGTH=MAX_BYTES+65536)
    if test_config: app.config.update(test_config)
    login=LoginManager(app); login.login_view='login_page'
    def connect():
        conn=sqlite3.connect(app.config['DATABASE']); conn.row_factory=sqlite3.Row; return conn
    with connect() as conn:
        initialize(conn)
        conn.executemany('INSERT OR IGNORE INTO users(username,password_hash,display_name) VALUES (?,?,?)',[(name,generate_password_hash('Lab11Demo!'),display) for name,display in [('student','John Paolo'),('classmate','Anna Reyes')]])
    conn.close()
    class User(UserMixin):
        def __init__(self,row): self.id=row['id']; self.display_name=row['display_name']; self.image_filename=row['image_filename']
    @login.user_loader
    def load_user(uid):
        with connect() as conn: row=conn.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
        conn.close(); return User(row) if row else None
    @app.before_request
    def csrf():
        if 'csrf' not in session: session['csrf']=secrets.token_hex(32)
        if request.method=='POST' and not secrets.compare_digest(request.form.get('csrf',''),session['csrf']): abort(400)
    @app.route('/login',methods=['GET','POST'])
    def login_page():
        if request.method=='POST':
            with connect() as conn: row=conn.execute('SELECT * FROM users WHERE username=?',(request.form.get('username',''),)).fetchone()
            conn.close()
            if row and check_password_hash(row['password_hash'],request.form.get('password','')):
                login_user(User(row)); return redirect(url_for('dashboard'))
            flash('Invalid username or password.')
        return render_template('login.html')
    @app.route('/')
    @login_required
    def dashboard(): return render_template('dashboard.html',user=current_user)
    @app.post('/profile')
    @login_required
    def profile():
        file=request.files.get('image')
        try:
            with connect() as conn:
                update_profile(conn,current_user.id,request.form.get('display_name',''),app.config['UPLOAD_FOLDER'],secure_filename(file.filename) if file and file.filename else None,file.mimetype if file else None,file.read(MAX_BYTES+1) if file else None)
            flash('Profile updated successfully.')
        except ValueError as exc: flash(str(exc))
        finally:
            if 'conn' in locals(): conn.close()
        return redirect(url_for('dashboard'))
    @app.post('/logout')
    @login_required
    def logout(): logout_user(); return redirect(url_for('login_page'))
    return app

if __name__=='__main__': create_app().run(debug=False)
