import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-001-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-001-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-001-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-001-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.total_opal([]) == 0, "total_opal([]) must be 0"
    assert app.total_opal([1, 2, 3]) == 6, "total_opal([1, 2, 3]) must be 6"
    utils = _load(workdir, 'utils')
    assert utils.triple_opal(2) == 6, "triple_opal(2) must be 6"
    assert utils.triple_opal(0) == 0, "triple_opal(0) must be 0"
    return True
