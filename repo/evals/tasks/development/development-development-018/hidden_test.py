from pathlib import Path
def check(workdir):
    text = (Path(workdir) / 'result.txt').read_text(encoding='utf-8')
    assert 'RESULT-OK:DEV-018' in text, 'expected result marker missing'
    assert 'RESULT-WRONG' not in text, 'wrong result marker present'
    return True
