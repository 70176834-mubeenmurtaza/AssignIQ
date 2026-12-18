import streamlit as st
from dotenv import load_dotenv
from src.ai_review import review
from src.api_checks import check_github, check_gemini
load_dotenv()
from src.ml_engine import *
from src.excel_reader import load_student_sheet
from src.overall_marks import overall_marks
LOGO = ROOT / "assets" / "assigniq-logo.png"
st.set_page_config(page_title="AssignIQ | Assignment Evaluation", page_icon=str(LOGO), layout="wide")
st.markdown("""<style>
.stApp {background:#f4f7fb;color:#17243d;}
[data-testid="stHeader"] {background:rgba(244,247,251,.95);}
.block-container {max-width:1240px;padding:2.6rem 2.5rem 3rem;}
[data-testid="stSidebar"] {background:#07152e;border-right:1px solid #1e3554;}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {padding-top:1.3rem;}
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3, [data-testid="stSidebar"] p,
[data-testid="stSidebar"] label, [data-testid="stSidebar"] span {color:#e5eefb;}
[data-testid="stSidebar"] hr {border-color:#263954;}
[data-testid="stSidebar"] [data-testid="stImage"] img {border-radius:12px;}
[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] svg {color:#d4e4ff;}
[data-testid="stMetric"] {background:#fff;border:1px solid #dce5f0;border-radius:12px;padding:19px;box-shadow:0 4px 14px #102b5510;border-top:3px solid #2563eb;}
[data-testid="stMetricLabel"] {color:#52657f;}
[data-testid="stMetricValue"] {color:#102347;}
[data-testid="stFileUploader"] {background:#fff;border:1px solid #dce5f0;border-radius:12px;padding:18px;box-shadow:0 3px 12px #102b5508;}
[data-testid="stFileUploaderDropzone"] {background:#edf4ff;border:1px dashed #9db8e5;border-radius:9px;}
.stButton button,.stDownloadButton button {border-radius:8px;font-weight:600;min-height:42px;}
.stButton button[kind="primary"] {background:#1d4ed8;color:#fff;border:1px solid #1d4ed8;box-shadow:0 4px 10px #1d4ed81f;}
.stButton button[kind="primary"]:hover {background:#163dab;color:#fff;}
[data-baseweb="tab-list"] {gap:10px;background:#fff;border:1px solid #dce5f0;border-radius:10px;padding:5px 10px;}
[data-baseweb="tab"] {padding:10px 14px;font-weight:600;}
[data-testid="stDataFrame"],[data-testid="stDataEditor"] {border-radius:10px;overflow:hidden;}
.hero {background:linear-gradient(110deg,#08172f 0%,#112d54 72%,#153b6a 100%);border:1px solid #17375e;border-radius:15px;padding:32px 36px;margin-bottom:24px;box-shadow:0 8px 24px #142f5420;}
.hero h1 {font-size:2.45rem;line-height:1.15;color:#fff;margin:0;padding:0;letter-spacing:-1px;}
.hero p {font-size:1rem;color:#c6d9f5;margin:10px 0 0;}
.hero strong {color:#61c5ff;}
@media(max-width:720px){.block-container{padding:1.5rem 1rem;} .hero{padding:24px;}.hero h1{font-size:1.9rem;}}
</style><div class="hero"><h1>Assign<strong>IQ</strong></h1><p>AI-powered assignment evaluation</p></div>""",unsafe_allow_html=True)
with st.sidebar:
    st.image(str(LOGO),use_container_width=True)
    st.markdown("**Teacher workspace**")
    st.caption("Assignment assessment and grading")
    st.divider()
mode=st.sidebar.radio('Evaluation mode',['Universal assignments','Original A1–C3 (Random Forest)'])
st.sidebar.caption('All suggested marks require teacher verification.')
if mode=='Universal assignments':
    from src.universal_ui import render
    render()
    st.stop()
model_path=DATA/'model.joblib'
bundle=joblib.load(model_path)
st.warning('Prototype: trained on provisional heuristic labels, not teacher grades.' if bundle['mode']=='provisional' else 'Teacher-trained model: predictions still require review.')
a,b,c=st.tabs(['Evaluate assignments','Teacher review & training','Model insights'])
with a:
    st.subheader('Start a new evaluation')
    st.caption('Upload the student spreadsheet and assignment requirements, or use the included demo.')
    demo=st.checkbox('Use included assignment and student spreadsheet',value=False,disabled=not (DATA/'AI_Assignment_Section_C.xlsx').exists())
    left,right=st.columns(2)
    with left:
        sheet=st.file_uploader('01 · Student Excel spreadsheet',type=['xlsx'])
    with right:
        specs=st.file_uploader('02 · Assignment requirements',type=['pdf','txt'],accept_multiple_files=True,help='Upload both requirement PDFs together. All documents are used for evaluation.')
        if specs:
            st.caption(f'{len(specs)} document(s) selected · '+ ' · '.join(x.name for x in specs))
    local=st.checkbox('Use included cached repositories (offline demo)',value=demo,disabled=not (DATA/'submissions').exists())
    token=st.text_input('GitHub token (optional)',type='password') or os.getenv('GITHUB_TOKEN','')
    ai_key=st.text_input('Gemini API key',type='password') or os.getenv('GEMINI_API_KEY','')
    ai_model=st.text_input('Gemini model ID',value=os.getenv('GEMINI_MODEL','gemini-3.5-flash-lite'))
    ai_enabled=st.checkbox('Enable Gemini feedback (sends assignment and submission excerpts to Google)',value=False)
    x,y=st.columns(2)
    if x.button('Test GitHub connection'):
        ok,msg=check_github(token); (st.success if ok else st.error)(msg)
    if y.button('Test Gemini connection'):
        ok,msg=check_gemini(ai_key,ai_model); (st.success if ok else st.error)(msg)
    if ai_enabled and not ai_key: st.warning('Configure a Gemini key before enabling feedback.')
    if st.button('Evaluate submissions',type='primary'):
        try:
            source=sheet if sheet else DATA/'AI_Assignment_Section_C.xlsx' if demo else None
            if source is None: raise ValueError('Upload student spreadsheet')
            try: students=load_student_sheet(source)
            except ValueError:
                if hasattr(source,'seek'): source.seek(0)
                students=pd.read_excel(source,dtype=str).fillna(''); students=students.rename(columns={'student_id':'Student ID','student_name':'Name','github_url':'GitHub Repository Link'})
                if not {'Student ID','Name','GitHub Repository Link'}.issubset(students): raise ValueError('Required columns: Student ID, Name, GitHub Repository Link')
            if specs:
                documents=[]
                for spec in specs:
                    content=pdf_text(spec.getvalue()) if spec.name.lower().endswith('.pdf') else spec.getvalue().decode('utf-8')
                    if not content.strip(): raise ValueError(f'No readable text in {spec.name}')
                    documents.append(content)
                text='\n\n'.join(documents)
            elif demo: text=pdf_text((ROOT/'uploads'/'assignment.pdf').read_bytes())
            else: raise ValueError('Upload assignment requirements')
            if not text.strip(): raise ValueError('No readable text in assignment')
            tasks=parse_requirements(text)
            if specs:
                tasks={}; common=[]
                for document in documents:
                    parsed=parse_requirements(document)
                    for key,value in parsed.items():
                        if key=='GENERAL': common.append(value)
                        else: tasks[key]=tasks.get(key,'')+'\n'+value
                if tasks:
                    tasks={key:value+'\n'+'\n'.join(common) for key,value in tasks.items()}
                else: tasks={'GENERAL': '\n\n'.join(common)}
                st.success(f'Using all {len(specs)} uploaded requirement documents.')
            if students.empty: raise ValueError('No student rows found')
            if local and (sheet or not demo): raise ValueError('Cached repositories are only for the included demo. Disable offline mode for uploaded Excel.')
            if not local:
                ok,msg=check_github(token)
                if not ok: raise ValueError(msg)
            if ai_enabled:
                ok,msg=check_gemini(ai_key,ai_model)
                if not ok: raise ValueError(msg)
            rows=[]; details=[]; progress=st.progress(0)
            for i,(_,s) in enumerate(students.iterrows()):
                sid=str(s['Student ID']); name=str(s['Name']); url=str(s['GitHub Repository Link']); base={'student_id':sid,'student_name':name,'github_url':url}
                try:
                    p=DATA/'submissions'/sid
                    if not re.fullmatch(r'[\w-]+',sid): raise ValueError('Invalid student ID')
                    files=local_files(p) if local and p.is_dir() else ([] if local else github_files(url,token))
                    found=False
                    for task,f,e in evaluate_files(files,tasks):
                        found=True; pred=float(bundle['model'].predict(pd.DataFrame([f])[FEATURES])[0]); rows.append({**base,'task':task,**f,'predicted_marks':round(np.clip(pred,0,10),2),'actual_marks':None,'status':'Teacher review required','model_mode':bundle['mode']}); details.extend([{**base,'task':task,**x} for x in e])
                        if ai_enabled and ai_key:
                            selected=[(n,b) for n,b in files if task=='GENERAL' or task in [m.upper() for m in TASK_RE.findall(n)]]
                            rows[-1]['ai_feedback']=review(ai_key,ai_model,tasks[task],selected)
                    if not found: rows.append({**base,'status':'No matching submission; review task naming or repository availability'})
                except Exception as ex: rows.append({**base,'status':str(ex)})
                progress.progress((i+1)/max(1,len(students)))
            st.session_state.results=pd.DataFrame(rows); st.session_state.evidence=pd.DataFrame(details)
        except Exception as ex: st.error(str(ex))
    if 'results' in st.session_state:
        r=st.session_state.results; e=st.session_state.evidence
        st.divider()
        st.subheader('Evaluation overview')
        scores=pd.to_numeric(r.get('predicted_marks',pd.Series(dtype=float)),errors='coerce').dropna()
        k1,k2,k3,k4=st.columns(4)
        k1.metric('Students',r['student_id'].nunique() if 'student_id' in r else 0)
        k2.metric('Scored tasks',len(scores))
        k3.metric('Average predicted',f'{scores.mean():.2f} / 10' if len(scores) else '—')
        k4.metric('Unscored rows',len(r)-len(scores))
        if len(scores):
            st.markdown('**Predicted marks distribution**')
            bins=pd.cut(scores,[-0.01,2,4,6,8,10],labels=['0–2','2–4','4–6','6–8','8–10'],include_lowest=True)
            st.bar_chart(bins.value_counts(sort=False),color='#2563eb')
        summary=overall_marks(r)
        st.markdown('**Overall student marks**')
        st.caption('Base: average of distinct scored A1–C3 tasks (minimum 3), out of 10. All nine scored tasks earn 5 provisional bonus marks. Fewer than 3 require review. Teacher must verify completion.')
        st.dataframe(summary,use_container_width=True,hide_index=True)
        st.markdown('**Task-wise student results**')
        st.dataframe(r,use_container_width=True,hide_index=True)
        if 'ai_feedback' in r:
            st.subheader('Gemini feedback')
            st.dataframe(r[['student_name','task','ai_feedback']],hide_index=True,use_container_width=True)
        with st.expander('Inspect requirement evidence'):
            st.dataframe(e,use_container_width=True,hide_index=True)
        out=io.BytesIO()
        with pd.ExcelWriter(out,engine='openpyxl') as w: summary.to_excel(w,index=False,sheet_name='Overall Marks'); r.to_excel(w,index=False,sheet_name='Results'); e.to_excel(w,index=False,sheet_name='Evidence')
        st.download_button('Download Excel results',out.getvalue(),'evaluation.xlsx'); st.download_button('Download results for teacher labelling',r.to_csv(index=False),'teacher_labels.csv')
with b:
    st.subheader('Improve the model with verified grades')
    st.write('Enter verified marks out of 10, then train. Blank grades are excluded. Do not copy predicted grades as ground truth.')
    template=pd.read_csv(DATA/'ml_training_template.csv',dtype={'student_id':str}); upload=st.file_uploader('Upload labelled feature CSV',type=['csv']); d=pd.read_csv(upload,dtype={'student_id':str}) if upload else template
    st.download_button('Download training template',template.to_csv(index=False),'ml_training_template.csv')
    edited=st.data_editor(d,disabled=[x for x in d.columns if x!='actual_marks'],key='labels')
    if st.button('Train on teacher marks'):
        try:
            bundle=train(edited,mode='teacher'); edited.to_csv(DATA/'teacher_verified_features.csv',index=False); st.success('Teacher model saved. Refresh or evaluate again to use it.')
        except Exception as ex: st.error(str(ex))
with c:
    st.subheader('Model transparency')
    st.json({k:v for k,v in bundle.items() if k!='model'}); st.write('Holdout MAE uses student-disjoint groups. Provisional MAE measures agreement with heuristic labels only, not real grading accuracy. Static evidence cannot prove code correctness; student code is never executed. Missing task IDs are not automatically treated as failed assignments.')
