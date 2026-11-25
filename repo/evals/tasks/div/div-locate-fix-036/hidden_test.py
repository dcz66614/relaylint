import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-036-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-036-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-036-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-036-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.is_big_valley(10) == False, "is_big_valley(10) must be False"
    assert app.is_big_valley(11) == True, "is_big_valley(11) must be True"
    utils = _load(workdir, 'utils')
    assert utils.join_valley(['a', 'b']) == 'a b', "join_valley(['a', 'b']) must be 'a b'"
    assert utils.join_valley([]) == '', "join_valley([]) must be ''"
    return True
