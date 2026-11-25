import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-061-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-061-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-061-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-061-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.get_name_cipher({'name': 'Ann'}) == 'Ann', "get_name_cipher({'name': 'Ann'}) must be 'Ann'"
    utils = _load(workdir, 'utils')
    assert utils.last_cipher([5, 6]) == 6, "last_cipher([5, 6]) must be 6"
    return True
