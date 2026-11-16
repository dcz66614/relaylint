from pathlib import Path
def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:HEL-026' in text, 'fix marker missing'
    assert 'BUG:HEL-026' not in text, 'bug marker still present'
    return True
