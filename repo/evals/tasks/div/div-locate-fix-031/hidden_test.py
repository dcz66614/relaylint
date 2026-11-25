import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-031-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-031-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-031-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-031-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.numbers_umbra(3) == [1, 2, 3], "numbers_umbra(3) must be [1, 2, 3]"
    assert app.numbers_umbra(0) == [], "numbers_umbra(0) must be []"
    utils = _load(workdir, 'utils')
    assert utils.reverse_umbra([1, 2]) == [2, 1], "reverse_umbra([1, 2]) must be [2, 1]"
    assert utils.reverse_umbra([]) == [], "reverse_umbra([]) must be []"
    return True
