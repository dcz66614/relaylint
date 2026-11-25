import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-096-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-096-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-096-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-096-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.is_valid_jungle(0) == True, "is_valid_jungle(0) must be True"
    assert app.is_valid_jungle(-1) == False, "is_valid_jungle(-1) must be False"
    utils = _load(workdir, 'utils')
    assert utils.title_jungle('hello world') == 'Hello World', "title_jungle('hello world') must be 'Hello World'"
    return True
