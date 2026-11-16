from pathlib import Path
def check(workdir):
    text = (Path(workdir) / 'shared.txt').read_text(encoding='utf-8')
    assert 'ROLE-A-DONE' in text and 'ROLE-B-DONE' in text, 'both roles must contribute'
    assert 'CONFLICT' not in text, 'unresolved conflict marker present'
    return True
