import re, json, io, os, tempfile, zipfile
from pathlib import Path
import numpy as np
import pandas as pd
import fitz
import requests
from time import monotonic
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error
import joblib
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
FEATURES=['coverage','mean_similarity','code_similarity','report_similarity','code_lines','output_chars','report_words','has_notebook','has_report','has_disclosure']
TASK_RE=re.compile(r'(?i)(?<![a-z0-9])([ABC][123])(?![a-z0-9])')
def pdf_text(raw):
    with fitz.open(stream=raw,filetype='pdf') as doc: return '\n'.join(p.get_text() for p in doc)
def parse_requirements(text):
    matches=list(re.finditer(r'(?im)^\s*Task\s+([ABC][123])\s*[|—-]\s*([^\n]+)',text))
    if not matches: return {'GENERAL':text}
    return {m[1].upper():re.split(r'(?im)^\s*5\s+Requirements\s+Common',text[m.start():matches[i+1].start() if i+1<len(matches) else len(text)])[0] for i,m in enumerate(matches)}
def requirements(text):
    lines=re.split(r'\n(?=\s*(?:\d+\.|[•●-]\s))',text)
    if len(lines)<3: lines=text.splitlines()
    return [re.sub(r'^\s*(?:\d+\.|[•●-])\s*','',s).strip()[:1500] for s in lines if len(s.strip())>25][:60] or [text]
def extract(files):
    code=[]; report=[]; outputs=[]; disclosure=False; notebook=False; pdf=False
    for name,raw in files:
        suffix=Path(name).suffix.lower()
        try:
            if 'disclosure' in name.lower(): disclosure=True
            if suffix=='.ipynb':
                notebook=True
                for c in json.loads(raw).get('cells',[]):
                    s=''.join(c.get('source',[]))
                    (code if c.get('cell_type')=='code' else report).append(s)
                    for o in c.get('outputs',[]):
                        for v in [o.get('text',''),o.get('data',{}).get('text/plain','')]: outputs.append(''.join(v)[:10000])
            elif suffix=='.py': code.append(raw.decode(errors='replace'))
            elif suffix=='.pdf': pdf=True; report.append(pdf_text(raw))
            elif suffix in ('.md','.txt'): report.append(raw.decode(errors='replace'))
        except Exception: continue
    return '\n'.join(code), '\n'.join(report), '\n'.join(outputs), notebook,pdf,disclosure

def features(text, files):
    code,report,out,nb,pdf,disclosure=extract(files)
    req=requirements(text)
    chunks=lambda s:[s[i:i+900] for i in range(0,min(len(s),180000),900)] or ['']
    docs=chunks(code)+chunks(report)+chunks(out); nc=len(chunks(code)); nr=len(chunks(report))
    try:
        mat=TfidfVectorizer(ngram_range=(1,2),token_pattern=r'(?u)\b\w+\b',sublinear_tf=True).fit_transform(req+docs)
        sim=(mat[:len(req)]@mat[len(req):].T).toarray(); best=sim.max(axis=1); cs=sim[:,:nc].max(axis=1); rs=sim[:,nc:nc+nr].max(axis=1)
    except ValueError: best=cs=rs=np.zeros(len(req)); sim=np.zeros((len(req),len(docs)))
    f=dict(zip(FEATURES,[float((best>=.12).mean()),float(best.mean()),float(cs.mean()),float(rs.mean()),len(code.splitlines()),len(out),len(report.split()),int(nb),int(pdf),int(disclosure)]))
    evidence=[{'requirement':r,'similarity':round(float(b),3),'status':'Evidence candidate' if b>=.12 else 'Needs review','excerpt':docs[int(sim[i].argmax())][:350] if b>=.12 else ''} for i,(r,b) in enumerate(zip(req,best))]
    return f,evidence

def local_files(path):
    return [(str(p.relative_to(path)),p.read_bytes()) for p in path.rglob('*') if p.is_file() and p.suffix.lower() in ('.py','.ipynb','.pdf','.md','.txt') and p.stat().st_size<=25_000_000]
def normalize_github_url(url):
    from urllib.parse import urlsplit
    url=str(url).strip().strip('<>')
    if url.lower().startswith(('github.com/','www.github.com/')): url='https://'+url
    parsed=urlsplit(url)
    if parsed.scheme not in ('http','https') or parsed.netloc.lower() not in ('github.com','www.github.com'):
        raise ValueError('Expected a GitHub repository URL')
    parts=parsed.path.strip('/').split('/')
    if len(parts)<2 or not all(re.fullmatch(r'[\w.-]+',x) and x not in ('.','..') for x in parts[:2]):
        raise ValueError('Invalid GitHub owner or repository')
    owner,repo=parts[:2]; repo=repo.removesuffix('.git')
    if not repo: raise ValueError('Missing repository name')
    return owner,repo

def github_files(url,token='',extensions=None):
    extensions=extensions or ('.py','.ipynb','.pdf','.md','.txt')
    owner,repo=normalize_github_url(url); headers={'Accept':'application/vnd.github+json'}
    if token.strip(): headers['Authorization']='Bearer '+token.strip()
    started=monotonic()
    with requests.get(f'https://api.github.com/repos/{owner}/{repo}/zipball',headers=headers,timeout=(8,25),stream=True) as r:
        if r.status_code==401: raise ValueError('GitHub token invalid or expired (401)')
        if r.status_code==404: raise ValueError('Repository not found or access denied (404)')
        if r.status_code in (403,429): raise ValueError('GitHub access restricted or rate limit reached')
        r.raise_for_status(); buf=io.BytesIO()
        for chunk in r.iter_content(65536):
            if monotonic()-started>90:
                raise requests.Timeout('Repository download took too long')
            buf.write(chunk)
            if buf.tell()>150_000_000: raise ValueError('Repository archive exceeds 150 MB')
    with zipfile.ZipFile(buf) as z:
        selected=[i for i in z.infolist() if not i.is_dir() and Path(i.filename).suffix.lower() in extensions and i.file_size<=25_000_000]
        if sum(i.file_size for i in selected)>200_000_000: raise ValueError('Selected files exceed 200 MB')
        return [(i.filename.split('/',1)[-1],z.read(i)) for i in selected]
def evaluate_files(files,tasks):
    for task,text in tasks.items():
        selected=[(n,b) for n,b in files if task=='GENERAL' or task in [m.upper() for m in TASK_RE.findall(n)]]
        if not selected: continue
        selected += [(n,b) for n,b in files if 'disclosure' in n.lower() and (n,b) not in selected]
        yield task,*features(text,selected)
def provisional(f):
    return round(min(10, 5*f['coverage']+2*min(1,f['mean_similarity']/.35)+1*min(1,f['code_lines']/100)+.75*bool(f['output_chars'])+.75*f['has_report']+.5*f['has_disclosure']),2)
def train(df, path=DATA/'model.joblib', mode='teacher'):
    d=df.copy(); d['actual_marks']=pd.to_numeric(d['actual_marks'],errors='coerce'); d=d.dropna(subset=FEATURES+['actual_marks']); d=d[d.actual_marks.between(0,10)]
    if len(d)<8 or d.student_id.nunique()<4: raise ValueError('Need at least 8 labelled tasks from 4 students')
    a,b=next(GroupShuffleSplit(n_splits=1,test_size=.25,random_state=42).split(d,groups=d.student_id)); model=RandomForestRegressor(n_estimators=150,min_samples_leaf=2,random_state=42,n_jobs=-1); model.fit(d.iloc[a][FEATURES],d.iloc[a].actual_marks); mae=mean_absolute_error(d.iloc[b].actual_marks,model.predict(d.iloc[b][FEATURES])); model.fit(d[FEATURES],d.actual_marks)
    bundle={'model':model,'mode':mode,'rows':len(d),'holdout_mae':float(mae),'features':FEATURES}; joblib.dump(bundle,path); return bundle
