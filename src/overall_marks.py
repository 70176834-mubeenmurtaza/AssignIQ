import pandas as pd

TASKS = {f"{letter}{number}" for letter in "ABC" for number in range(1, 4)}

def overall_marks(results):
    columns = ['student_id','student_name','tasks_scored','base_marks','bonus_marks','overall_marks','maximum_marks','grading_status']
    rows = []
    if results.empty: return pd.DataFrame(columns=columns)
    for sid, group in results.groupby('student_id', sort=False, dropna=False):
        scores = pd.to_numeric(group.get('predicted_marks', pd.Series(index=group.index, dtype=float)), errors='coerce')
        tasks = group.get('task', pd.Series('', index=group.index)).astype(str).str.upper()
        valid = pd.DataFrame({'task':tasks,'score':scores})
        valid = valid[valid.task.isin(TASKS) & valid.score.between(0,10)].drop_duplicates('task')
        n = len(valid)
        base = round(float(valid.score.mean()),2) if n >= 3 else None
        bonus = 5 if n == 9 or (base is not None and base >= 8) else 0
        rows.append(dict(student_id=sid, student_name=group.student_name.iloc[0], tasks_scored=n, base_marks=base, bonus_marks=bonus, overall_marks=round(base+bonus,2) if base is not None else None, maximum_marks=10+bonus, grading_status='Provisional - teacher review' if n>=3 else 'Incomplete / review: fewer than 3 scored tasks'))
    return pd.DataFrame(rows, columns=columns)
