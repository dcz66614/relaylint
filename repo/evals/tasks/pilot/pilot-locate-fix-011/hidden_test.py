from pathlib import Path
def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:PIL-011' in text, 'fix marker missing'
    assert 'BUG:PIL-011' not in text, 'bug marker still present'
    return True
