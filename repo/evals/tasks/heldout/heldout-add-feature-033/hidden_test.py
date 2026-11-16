from pathlib import Path
def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:HEL-033' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    return True
