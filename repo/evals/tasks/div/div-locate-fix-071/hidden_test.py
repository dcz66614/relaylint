import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-071-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-071-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-071-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-071-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.add_all_engine([1], [2, 3]) == [1, 2, 3], "add_all_engine([1], [2, 3]) must be [1, 2, 3]"
    utils = _load(workdir, 'utils')
    assert utils.is_even_engine(4) == True, "is_even_engine(4) must be True"
    assert utils.is_even_engine(3) == False, "is_even_engine(3) must be False"
    return True
