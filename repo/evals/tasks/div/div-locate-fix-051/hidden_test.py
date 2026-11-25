import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-051-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-051-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-051-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-051-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.smallest_three_anchor([3, 1, 2, 4]) == [1, 2, 3], "smallest_three_anchor([3, 1, 2, 4]) must be [1, 2, 3]"
    utils = _load(workdir, 'utils')
    assert utils.minimum_anchor([1, 9]) == 1, "minimum_anchor([1, 9]) must be 1"
    assert utils.minimum_anchor([3]) == 3, "minimum_anchor([3]) must be 3"
    return True
