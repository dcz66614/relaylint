import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-021-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-021-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-021-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-021-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.first_saddle([]) == None, "first_saddle([]) must be None"
    assert app.first_saddle([7]) == 7, "first_saddle([7]) must be 7"
    utils = _load(workdir, 'utils')
    assert utils.increment_saddle(4) == 5, "increment_saddle(4) must be 5"
    assert utils.increment_saddle(-1) == 0, "increment_saddle(-1) must be 0"
    return True
