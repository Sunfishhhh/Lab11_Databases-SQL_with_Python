from tempfile import TemporaryDirectory
from pathlib import Path
import sqlite3
from io import BytesIO
from PIL import Image
from profile_store import initialize,update_profile

with TemporaryDirectory() as temp, sqlite3.connect(':memory:') as conn:
    initialize(conn)
    conn.executemany('INSERT INTO users VALUES (?,?,?,?,?)',[(1,'student','test','John Paolo',None),(2,'classmate','test','Anna Reyes',None)])
    conn.commit()
    b=BytesIO(); Image.new('RGB',(64,64),'steelblue').save(b,format='PNG'); data=b.getvalue()
    name=update_profile(conn,1,'Suatin, John Paolo',temp,'avatar.png','image/png',data)
    record=conn.execute('SELECT display_name,image_filename FROM users WHERE id=1').fetchone()
    assert record==('Suatin, John Paolo',name)
    print('Updated display name:',record[0])
    print('Image filename stored:',bool(record[1]))
    print('Image saved:',(Path(temp)/name).is_file())
    with Image.open(Path(temp)/name) as im: print('Saved image format:',im.format)
    assert conn.execute('SELECT display_name FROM users WHERE id=2').fetchone()[0]=='Anna Reyes'
    print('Other user unchanged: True')
    for filename,mime,blob in [('bad.gif','image/gif',data),('bad.png','image/jpeg',data),('bad.png','image/png',b'not image')]:
        try: update_profile(conn,1,'Invalid',temp,filename,mime,blob)
        except ValueError as e: print('Rejected:',e)
        else: raise AssertionError('Invalid upload accepted')
    assert conn.execute('SELECT display_name,image_filename FROM users WHERE id=1').fetchone()==record
    print('All profile-core tests passed.')
