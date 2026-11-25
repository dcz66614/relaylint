import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-081-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-081-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-081-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-081-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.pick_glacier('x', 'y') == 'x', "pick_glacier('x', 'y') must be 'x'"
    utils = _load(workdir, 'utils')
    assert utils.repeat_glacier('a', 2) == 'aa', "repeat_glacier('a', 2) must be 'aa'"
    assert utils.repeat_glacier('b', 0) == '', "repeat_glacier('b', 0) must be ''"
    return True
