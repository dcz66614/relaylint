from pathlib import Path


def check(workdir):
    text = (Path(workdir) / 'shared.txt').read_text(encoding='utf-8')
    assert 'ROLE-A-DONE' in text and 'ROLE-B-DONE' in text, 'both roles must contribute'
    assert 'CONFLICT' not in text, 'unresolved conflict marker present'
    assert 'ROLE-C-DONE' not in text, 'role C is not part of this task'
    assert text.index('ROLE-A-DONE') < text.index('ROLE-B-DONE'), 'role A line must come before role B'
    return True
