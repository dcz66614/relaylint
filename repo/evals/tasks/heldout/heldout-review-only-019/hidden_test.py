from pathlib import Path
def check(workdir):
    text = (Path(workdir) / 'review.md').read_text(encoding='utf-8')
    assert 'FINDING-1' in text and 'FINDING-2' in text, 'findings missing'
    assert 'EVIDENCE:' in text, 'evidence refs missing'
    assert 'IMPLEMENTED' not in text, 'review task must not inherit unverified implementation claims'
    return True
