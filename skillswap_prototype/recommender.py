# recommender.py - simple content-based recommender using Jaccard similarity on skills
from models import list_all_users, get_user_by_id
import math

def jaccard(a, b):
    if not a and not b: return 0.0
    sa, sb = set(a), set(b)
    inter = sa.intersection(sb)
    uni = sa.union(sb)
    return len(inter)/len(uni) if len(uni)>0 else 0.0

def recommend_for(user_id, top_n=5):
    base = get_user_by_id(user_id)
    if not base:
        return []
    users = list_all_users()
    scores = []
    for u in users:
        if u['id']==user_id: continue
        # compare base skills_learn with other's skills_teach
        score_skill = jaccard(base.get('skills_learn',[]), u.get('skills_teach',[]))
        # location boost if same city
        loc_boost = 0.1 if base.get('location') and base.get('location')==u.get('location') else 0.0
        score = score_skill + loc_boost
        if score>0:
            scores.append({'user_id': u['id'], 'name': u['name'], 'score': round(score,3), 'skills_teach': u.get('skills_teach',[]), 'location': u.get('location')})
    scores.sort(key=lambda x: x['score'], reverse=True)
    return scores[:top_n]
