import requests
import re

def check_github(token):
    try:
        headers={'Authorization':'Bearer '+token.strip()} if token.strip() else {}
        r=requests.get('https://api.github.com/user' if headers else 'https://api.github.com/rate_limit',headers=headers,timeout=15)
        return r.ok, 'GitHub connection successful' if r.ok else f'GitHub HTTP {r.status_code}: check token or access limits.'
    except requests.RequestException: return False,'GitHub connection failed; check internet.'

def check_gemini(key,model):
    if not key.strip() or not re.fullmatch(r'[a-zA-Z0-9._-]+',model): return False,'Enter a valid key and model ID.'
    try:
        r=requests.post('https://generativelanguage.googleapis.com/v1beta/models/'+model+':generateContent',headers={'x-goog-api-key':key.strip()},json={'contents':[{'parts':[{'text':'Reply with OK.'}]}]},timeout=30)
        return r.ok and bool(r.json().get('candidates')), 'Gemini request returned HTTP '+str(r.status_code)
    except (requests.RequestException,ValueError): return False,'Gemini connection failed.'
