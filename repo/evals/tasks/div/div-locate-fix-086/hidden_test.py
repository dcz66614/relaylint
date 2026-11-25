import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-086-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-086-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-086-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-086-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.total_positive_horizon([1, 2, 3]) == 6, "total_positive_horizon([1, 2, 3]) must be 6"
    assert app.total_positive_horizon([]) == 0, "total_positive_horizon([]) must be 0"
    utils = _load(workdir, 'utils')
    assert utils.split_horizon('a b') == ['a', 'b'], "split_horizon('a b') must be ['a', 'b']"
    return True
