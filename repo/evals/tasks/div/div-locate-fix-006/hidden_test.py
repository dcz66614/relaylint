import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-006-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-006-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-006-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-006-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.scale_prairie([1, 2]) == [2, 4], "scale_prairie([1, 2]) must be [2, 4]"
    assert app.scale_prairie([]) == [], "scale_prairie([]) must be []"
    utils = _load(workdir, 'utils')
    assert utils.square_prairie(3) == 9, "square_prairie(3) must be 9"
    assert utils.square_prairie(0) == 0, "square_prairie(0) must be 0"
    return True
