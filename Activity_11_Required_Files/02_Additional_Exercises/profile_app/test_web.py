# Run locally after installing requirements. Tests the actual Flask routes.
from tempfile import TemporaryDirectory
from pathlib import Path
from io import BytesIO
from PIL import Image
from app import create_app
import sqlite3

with TemporaryDirectory() as temp:
    db=Path(temp)/'test.db'; uploads=Path(temp)/'uploads'
    app=create_app({'TESTING':True,'DATABASE':db,'UPLOAD_FOLDER':uploads})
    client=app.test_client()
    assert client.get('/').status_code==302
    client.get('/login')
    with client.session_transaction() as s: csrf=s['csrf']
    response=client.post('/login',data={'username':'student','password':'Lab11Demo!','csrf':csrf},follow_redirects=True)
    assert b'Profile Dashboard' in response.data
    image=BytesIO(); Image.new('RGB',(64,64),'blue').save(image,format='PNG'); image.seek(0)
    response=client.post('/profile',data={'csrf':csrf,'display_name':'Suatin, John Paolo','user_id':'2','image':(image,'avatar.png')},follow_redirects=True)
    assert b'Profile updated successfully.' in response.data and b'Suatin, John Paolo' in response.data and b'/static/uploads/' in response.data
    with sqlite3.connect(db) as conn:
        row=conn.execute('SELECT display_name,image_filename FROM users WHERE username=?',('student',)).fetchone()
        assert row[0]=='Suatin, John Paolo' and (uploads/row[1]).exists()
        assert conn.execute('SELECT display_name FROM users WHERE username=?',('classmate',)).fetchone()[0]=='Anna Reyes'
    print('Flask login, dashboard, image upload, flash message and account isolation passed.')
