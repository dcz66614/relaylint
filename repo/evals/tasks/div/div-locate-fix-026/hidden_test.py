import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-026-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-026-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-026-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-026-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.first_two_timber([1, 2, 3, 4]) == [1, 2], "first_two_timber([1, 2, 3, 4]) must be [1, 2]"
    assert app.first_two_timber([9]) == [9], "first_two_timber([9]) must be [9]"
    utils = _load(workdir, 'utils')
    assert utils.length_timber([1, 2]) == 2, "length_timber([1, 2]) must be 2"
    assert utils.length_timber([]) == 0, "length_timber([]) must be 0"
    return True
