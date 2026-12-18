"""Bounded repository downloads. Keep PDF parsing and Streamlit on the main thread."""
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from time import monotonic

import requests

from src.ml_engine import DATA, github_files, local_files


def submissions(students, local, token, on_wait):
    jobs = iter(enumerate(students.to_dict('records')))
    pending = {}

    def fetch(student):
        sid = student['Student ID']
        if local:
            import re
            if not re.fullmatch(r'[\w-]+', sid):
                raise ValueError('Invalid demo student ID')
            return local_files(DATA / 'submissions' / sid)
        return github_files(student['GitHub Repository Link'], token)

    pool = ThreadPoolExecutor(max_workers=3)
    try:
        while True:
            while len(pending) < 3:
                job = next(jobs, None)
                if job is None:
                    break
                index, student = job
                pending[pool.submit(fetch, student)] = (index, student, monotonic())
            if not pending:
                return
            on_wait([(s['Student ID'], int(monotonic()-start)) for _, s, start in pending.values()])
            done, _ = wait(pending, timeout=1, return_when=FIRST_COMPLETED)
            for future in done:
                index, student, _ = pending.pop(future)
                try:
                    files = future.result()
                except requests.Timeout:
                    yield index, student, [], 'GitHub download timed out. Check connection or repository size.'
                except requests.RequestException as exc:
                    code = exc.response.status_code if exc.response is not None else 'connection error'
                    yield index, student, [], f'GitHub download failed ({code}). Check the link and network.'
                except Exception as exc:
                    yield index, student, [], str(exc)
                else:
                    yield index, student, files, None
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
