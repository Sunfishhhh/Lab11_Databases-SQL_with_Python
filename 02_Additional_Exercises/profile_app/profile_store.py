import sqlite3
from pathlib import Path
from uuid import uuid4
from io import BytesIO
from PIL import Image, UnidentifiedImageError

ALLOWED={'.jpg':('JPEG','image/jpeg'),'.jpeg':('JPEG','image/jpeg'),'.png':('PNG','image/png')}
MAX_BYTES=2*1024*1024

def initialize(conn):
    conn.execute('CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, display_name TEXT NOT NULL, image_filename TEXT)')
    conn.commit()

def update_profile(conn, user_id, display_name, upload_dir, filename=None, mime=None, data=None):
    display_name=display_name.strip()
    if not display_name or len(display_name)>100: raise ValueError('Enter a display name of 1 to 100 characters.')
    row=conn.execute('SELECT image_filename FROM users WHERE id=?',(user_id,)).fetchone()
    if row is None: raise ValueError('User not found.')
    old=row[0]; new=old; target=None
    if filename:
        ext=Path(filename).suffix.lower()
        if ext not in ALLOWED or mime != ALLOWED[ext][1]: raise ValueError('Only matching JPG, JPEG or PNG images are allowed.')
        if not data or len(data)>MAX_BYTES: raise ValueError('Image must be between 1 byte and 2 MB.')
        try:
            with Image.open(BytesIO(data)) as im:
                if im.format!=ALLOWED[ext][0] or im.width*im.height>10_000_000: raise ValueError('Invalid image format or dimensions.')
                im.verify()
            # Re-encode rather than serving arbitrary uploaded bytes.
            with Image.open(BytesIO(data)) as im:
                im.load()
                clean=im.convert('RGB' if ext!='.png' else 'RGBA')
                upload_dir=Path(upload_dir); upload_dir.mkdir(parents=True,exist_ok=True)
                new=uuid4().hex+ext; target=upload_dir/new
                clean.save(target,format=ALLOWED[ext][0])
        except (UnidentifiedImageError,OSError,Image.DecompressionBombError) as exc:
            if target: target.unlink(missing_ok=True)
            raise ValueError('Invalid image file.') from exc
    try:
        conn.execute('UPDATE users SET display_name=?,image_filename=? WHERE id=?',(display_name,new,user_id)); conn.commit()
    except Exception:
        conn.rollback()
        if target: target.unlink(missing_ok=True)
        raise
    if target and old and Path(old).name==old: (Path(upload_dir)/old).unlink(missing_ok=True)
    return new
