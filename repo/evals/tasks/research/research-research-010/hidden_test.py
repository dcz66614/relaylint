from pathlib import Path
def check(workdir):
    text = (Path(workdir) / 'report.md').read_text(encoding='utf-8')
    assert 'CITATION:' in text, 'citations missing'
    assert 'LIMITATIONS' in text, 'limitations section missing'
    return True
