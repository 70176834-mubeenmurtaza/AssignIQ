import pandas as pd
import re

def load_student_sheet(uploaded_file):
    raw=pd.read_excel(uploaded_file,header=None,dtype=str).fillna('')
    aliases={'Name':{'name','studentname','fullname'},'Student ID':{'studentid','rollno','rollnumber','registrationno','registrationnumber','regno','studentnumber'},'GitHub Repository Link':{'githubrepositorylink','githuburl','githublink','github','repositoryurl','repositorylink','repourl'},'Section':{'section','class'}}
    for i,row in raw.head(30).iterrows():
        found={}
        for j,v in enumerate(row):
            key=re.sub(r'[^a-z0-9]','',str(v).lower())
            for name,opts in aliases.items():
                if key in opts: found[name]=j
        if {'Name','Student ID','GitHub Repository Link'}<=found.keys():
            df=pd.DataFrame({k:raw.iloc[i+1:,j].str.strip() for k,j in found.items()})
            if 'Section' not in df: df['Section']=''
            return df[(df.Name!='') & (df['Student ID']!='')].reset_index(drop=True)
    raise ValueError('Excel needs student name, ID and GitHub link columns.')
