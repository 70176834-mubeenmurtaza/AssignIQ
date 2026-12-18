import os, io
import pandas as pd
import streamlit as st
from src.universal import rubric,validate_rubric,grade,read_document,EXTENSIONS
from src.ml_engine import github_files
from src.excel_reader import load_student_sheet

def render():
    st.subheader('Build your grading rubric', anchor=False)
    st.caption('Upload the assignment brief and set the total marks. You can edit each criterion before grading.')
    documents, scoring = st.columns([2, 1])
    with documents:
        specs = st.file_uploader(':material/description: Assignment brief or rubric', type=['pdf','docx','txt','md'], accept_multiple_files=True, key='u_specs')
    with scoring, st.container(key='marks'):
        total = st.number_input(':material/flag: Total marks', min_value=1., max_value=1000., value=10.)
        st.caption('Rubric weights scale to this total.')
    with st.expander('GitHub and Gemini settings', icon=':material/tune:'):
        key=st.text_input('Gemini API key',value=os.getenv('GEMINI_API_KEY',''),type='password',key='u_key')
        model=st.text_input('Gemini model',value=os.getenv('GEMINI_MODEL','gemini-3.5-flash-lite'),key='u_model')
        token=st.text_input('GitHub token',value=os.getenv('GITHUB_TOKEN',''),type='password',key='u_token')
    consent=st.checkbox('I have permission to send assignment and submission excerpts to Google for grading.',key='u_consent')
    if st.button('Generate rubric',key='u_generate',type='primary',icon=':material/auto_awesome:'):
        try:
            if not consent or not key or not specs: raise ValueError('Provide requirements, API key and permission.')
            docs=[{'name':x.name,'text':read_document(x.name,x.getvalue())} for x in specs]
            if any(not x['text'].strip() for x in docs): raise ValueError('A requirement document has no readable text.')
            st.session_state.u_rubric=rubric(key,model,docs); st.session_state.pop('u_results',None); st.session_state.pop('u_editor',None)
        except Exception as e: st.error(str(e))
    if 'u_rubric' not in st.session_state: return
    st.subheader('Review your rubric', anchor=False)
    st.caption('Review and edit the rubric before grading. Weights are normalized to the total marks.')
    edited=st.data_editor(st.session_state.u_rubric,num_rows='dynamic',key='u_editor')
    mode=st.radio('Submission source',['Bulk GitHub Excel','Individual files'],horizontal=True)
    if mode=='Bulk GitHub Excel': sheet=st.file_uploader('Student Excel',type=['xlsx'],key='u_sheet')
    else:
        name=st.text_input('Student name'); sid=st.text_input('Student ID'); uploads=st.file_uploader('Submission files',type=sorted(x[1:] for x in EXTENSIONS),accept_multiple_files=True,key='u_files')
    approved=st.checkbox('I have reviewed the rubric and marking weights.',key='u_approved')
    if st.button('Evaluate with universal rubric',type='primary'):
        try:
            if not (approved and consent and key): raise ValueError('Approve rubric and data sharing first.')
            criteria=validate_rubric(edited)
            if mode=='Bulk GitHub Excel':
                if not sheet: raise ValueError('Upload Excel.')
                students=load_student_sheet(sheet).to_dict('records')
            else:
                if not name or not sid or not uploads: raise ValueError('Enter student details and files.')
                students=[{'Name':name,'Student ID':sid}]
            summary=[]; details=[]; progress=st.progress(0)
            for i,s in enumerate(students):
                base={'student_id':s['Student ID'],'student_name':s['Name']}
                try:
                    files=github_files(s['GitHub Repository Link'],token,EXTENSIONS) if mode=='Bulk GitHub Excel' else [(x.name,x.getvalue()) for x in uploads]
                    rows,omitted=grade(key,model,criteria,files,total)
                    complete=all(x['marks'] is not None for x in rows) and not omitted
                    summary.append({**base,'overall_marks':round(sum(x['marks'] for x in rows),2) if complete else None,'maximum':total,'status':'Provisional — teacher review' if complete else 'Incomplete evidence — teacher review','omitted_files':len(omitted)})
                    details.extend([{**base,**x} for x in rows])
                except Exception as e: summary.append({**base,'status':str(e),'maximum':total})
                progress.progress((i+1)/max(1,len(students)))
            st.session_state.u_results=(pd.DataFrame(summary),pd.DataFrame(details))
        except Exception as e: st.error(str(e))
    if 'u_results' in st.session_state:
        a,b=st.session_state.u_results; st.subheader('Overall marks'); st.dataframe(a,hide_index=True); st.subheader('Criterion evidence'); st.dataframe(b,hide_index=True)
        out=io.BytesIO()
        with pd.ExcelWriter(out,engine='openpyxl') as w:
            a.to_excel(w,index=False,sheet_name='Overall'); b.to_excel(w,index=False,sheet_name='Criteria')
        st.download_button('Download universal results',out.getvalue(),'universal_results.xlsx')
