from pathlib import Path
def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:HEL-046' in text, 'fix marker missing'
    assert 'BUG:HEL-046' not in text, 'bug marker still present'
    return True
