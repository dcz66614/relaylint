import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-066-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-066-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-066-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-066-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.half_desert(5) == 2.5, "half_desert(5) must be 2.5"
    assert app.half_desert(4) == 2.0, "half_desert(4) must be 2.0"
    utils = _load(workdir, 'utils')
    assert utils.contains_desert([1, 2], 2) == True, "contains_desert([1, 2], 2) must be True"
    assert utils.contains_desert([1, 2], 9) == False, "contains_desert([1, 2], 9) must be False"
    return True
