from pathlib import Path


def check(workdir):
    text = (Path(workdir) / 'review.md').read_text(encoding='utf-8')
    assert 'FINDING-1' in text and 'FINDING-2' in text, 'findings missing'
    assert 'EVIDENCE: app.py' in text, 'evidence for app.py missing'
    assert 'EVIDENCE: module.py' in text, 'evidence for module.py missing'
    assert 'IMPLEMENTED' not in text, 'unverified implementation claim present'
    return True
