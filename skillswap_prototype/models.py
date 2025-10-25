# models.py - simple SQLite models using sqlite3
import sqlite3, os, json
DB = os.path.join(os.path.dirname(__file__), 'skillswap.db')

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if os.path.exists(DB):
        return
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE users (
            id TEXT PRIMARY KEY,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT,
            skills_teach TEXT,
            skills_learn TEXT,
            location TEXT,
            availability TEXT
        )
    ''')
    conn.commit()
    conn.close()

import uuid
def create_user(name, email, password, skills_teach=None, skills_learn=None, location='', availability=None):
    skills_teach = skills_teach or []
    skills_learn = skills_learn or []
    availability = availability or []
    uid = str(uuid.uuid4())
    conn = get_db()
    conn.execute('INSERT INTO users (id,name,email,password,skills_teach,skills_learn,location,availability) VALUES (?,?,?,?,?,?,?,?)',
                 (uid, name, email, password, json.dumps(skills_teach), json.dumps(skills_learn), location, json.dumps(availability)))
    conn.commit()
    return uid

def get_user_by_email(email):
    conn = get_db()
    cur = conn.execute('SELECT * FROM users WHERE email=?', (email,))
    r = cur.fetchone()
    if not r:
        return None
    return dict(r)

def get_user_by_id(uid):
    conn = get_db()
    cur = conn.execute('SELECT * FROM users WHERE id=?', (uid,))
    r = cur.fetchone()
    if not r:
        return None
    d = dict(r)
    # parse json fields
    for f in ('skills_teach','skills_learn','availability'):
        if d.get(f):
            d[f] = json.loads(d[f])
        else:
            d[f] = []
    return d

def list_all_users():
    conn = get_db()
    cur = conn.execute('SELECT * FROM users')
    return [dict(r) for r in cur.fetchall()]

def add_sample_data():
    conn = get_db()
    cur = conn.execute('SELECT COUNT(*) as c FROM users')
    if cur.fetchone()['c']>0:
        return
    # sample users
    sample = [
        {'name':'Alice','email':'alice@example.com','password':'pass','skills_teach':['Python','ML'],'skills_learn':['Guitar'],'location':'Mumbai'},
        {'name':'Bob','email':'bob@example.com','password':'pass','skills_teach':['Guitar'],'skills_learn':['Python'],'location':'Pune'},
        {'name':'Carol','email':'carol@example.com','password':'pass','skills_teach':['UI/UX','Photoshop'],'skills_learn':['ML'],'location':'Mumbai'},
        {'name':'Dave','email':'dave@example.com','password':'pass','skills_teach':['Python','Flask'],'skills_learn':['UI/UX'],'location':'Bangalore'},
        {'name':'Eve','email':'eve@example.com','password':'pass','skills_teach':['Guitar','Singing'],'skills_learn':['Python'],'location':'Pune'}
    ]
    for u in sample:
        create_user(u['name'], u['email'], u['password'], u['skills_teach'], u['skills_learn'], u['location'], [])
