import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-091-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-091-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-091-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-091-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.compute_ivory(3, 9) == 6, "compute_ivory(3, 9) must be 6"
    utils = _load(workdir, 'utils')
    assert utils.strip_ivory(' a ') == 'a', "strip_ivory(' a ') must be 'a'"
    return True
