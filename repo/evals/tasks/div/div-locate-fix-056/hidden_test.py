import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-056-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-056-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-056-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-056-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.evens_bridge([1, 2, 3, 4]) == [2, 4], "evens_bridge([1, 2, 3, 4]) must be [2, 4]"
    assert app.evens_bridge([1, 3]) == [], "evens_bridge([1, 3]) must be []"
    utils = _load(workdir, 'utils')
    assert utils.first_bridge([5, 6]) == 5, "first_bridge([5, 6]) must be 5"
    return True
