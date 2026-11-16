from pathlib import Path
def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:PIL-001' in text, 'fix marker missing'
    assert 'BUG:PIL-001' not in text, 'bug marker still present'
    return True
