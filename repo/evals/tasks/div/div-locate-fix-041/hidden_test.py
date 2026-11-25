import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-041-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-041-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-041-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-041-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.greet_willow('Ann') == 'Hello Ann', "greet_willow('Ann') must be 'Hello Ann'"
    utils = _load(workdir, 'utils')
    assert utils.count_willow([1]) == 1, "count_willow([1]) must be 1"
    assert utils.count_willow([]) == 0, "count_willow([]) must be 0"
    return True
