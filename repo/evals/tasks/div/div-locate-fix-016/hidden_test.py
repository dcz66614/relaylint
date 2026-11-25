import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-016-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-016-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-016-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-016-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.diff_ridge(5, 2) == 3, "diff_ridge(5, 2) must be 3"
    assert app.diff_ridge(1, 1) == 0, "diff_ridge(1, 1) must be 0"
    utils = _load(workdir, 'utils')
    assert utils.negate_ridge(3) == -3, "negate_ridge(3) must be -3"
    assert utils.negate_ridge(0) == 0, "negate_ridge(0) must be 0"
    return True
