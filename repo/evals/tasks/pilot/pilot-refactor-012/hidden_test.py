from pathlib import Path
def check(workdir):
    text = (Path(workdir) / 'module.py').read_text(encoding='utf-8')
    assert 'def PIL-012_new(' in text, 'new function missing'
    assert 'def PIL-012_old(' not in text, 'old function still present'
    assert 'DO-NOT-TOUCH' in (Path(workdir) / 'frozen.py').read_text(encoding='utf-8'), 'frozen file altered'
    return True
