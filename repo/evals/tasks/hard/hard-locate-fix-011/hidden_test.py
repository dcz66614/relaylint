import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:HAR-011-A' in text, 'fix marker A missing'
    assert 'FIXED:HAR-011-C' in text, 'fix marker C missing'
    assert 'BUG:HAR-011-A' not in text, 'bug marker A still present'
    assert 'BUG:HAR-011-C' not in text, 'bug marker C still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:HAR-011-B' in utext, 'fix marker B missing'
    assert 'BUG:HAR-011-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.total([]) == 0, 'total([]) must be 0'
    assert app.total([5]) == 5, 'total([5]) must be 5'
    assert app.total([1, 2, 3]) == 6, 'total([1, 2, 3]) must be 6'
    assert app.VERSION == 2, 'VERSION must be 2'
    utils = _load(workdir, 'utils')
    assert utils.double_all([1, 2]) == [2, 4], 'double_all([1, 2]) must be [2, 4]'
    assert utils.double_all([]) == [], 'double_all([]) must be []'
    return True
