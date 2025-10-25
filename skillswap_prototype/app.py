# Prototype SkillSwap Flask app (SQLite-backed)
# Run: python app.py
from flask import Flask, request, jsonify, g
from models import init_db, get_db, User, create_user, get_user_by_email, get_user_by_id, add_sample_data
from recommender import recommend_for
import jwt, datetime, os

SECRET = os.getenv('SECRET_KEY', 'prototype-secret')

app = Flask(__name__)

@app.before_first_request
def startup():
    init_db()
    # add sample data if empty
    add_sample_data()

@app.route('/register', methods=['POST'])
def register():
    data = request.json or {}
    if not data.get('email') or not data.get('password'):
        return jsonify({'error':'email and password required'}), 400
    if get_user_by_email(data['email']):
        return jsonify({'error':'email exists'}), 400
    uid = create_user(name=data.get('name',''), email=data['email'],
                      password=data['password'],
                      skills_teach=data.get('skills_teach',[]),
                      skills_learn=data.get('skills_learn',[]),
                      location=data.get('location',''),
                      availability=data.get('availability',[]))
    token = jwt.encode({'user_id': uid, 'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7)}, SECRET, algorithm='HS256')
    return jsonify({'token': token, 'user_id': uid})

@app.route('/login', methods=['POST'])
def login():
    data = request.json or {}
    u = get_user_by_email(data.get('email',''))
    if not u or u['password'] != data.get('password',''):
        return jsonify({'error':'invalid credentials'}), 401
    token = jwt.encode({'user_id': u['id'], 'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7)}, SECRET, algorithm='HS256')
    return jsonify({'token': token, 'user_id': u['id']})

def auth_required(fn):
    from functools import wraps
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth = request.headers.get('Authorization','').replace('Bearer ','')
        if not auth:
            return jsonify({'error':'missing token'}), 401
        try:
            data = jwt.decode(auth, SECRET, algorithms=['HS256'])
        except Exception as e:
            return jsonify({'error':'invalid token', 'msg': str(e)}), 401
        g.user_id = data['user_id']
        return fn(*args, **kwargs)
    return wrapper

@app.route('/me', methods=['GET'])
@auth_required
def me():
    u = get_user_by_id(g.user_id)
    if not u:
        return jsonify({'error':'not found'}), 404
    return jsonify(u)

@app.route('/users', methods=['GET'])
def list_users():
    db = get_db()
    cur = db.execute('SELECT id, name, email, skills_teach, skills_learn, location FROM users')
    rows = cur.fetchall()
    out = []
    for r in rows:
        out.append({'id': r['id'], 'name': r['name'], 'email': r['email'],
                    'skills_teach': json.loads(r['skills_teach'] or '[]'),
                    'skills_learn': json.loads(r['skills_learn'] or '[]'),
                    'location': r['location'] })
    return jsonify(out)

@app.route('/matches/<user_id>', methods=['GET'])
def matches(user_id):
    n = int(request.args.get('n', 5))
    recs = recommend_for(user_id, top_n=n)
    return jsonify({'user_id': user_id, 'recommended': recs})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
