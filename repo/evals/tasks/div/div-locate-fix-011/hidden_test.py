import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-011-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-011-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-011-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-011-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.is_empty_quartz([]) == True, "is_empty_quartz([]) must be True"
    assert app.is_empty_quartz([1]) == False, "is_empty_quartz([1]) must be False"
    utils = _load(workdir, 'utils')
    assert utils.halve_quartz(6) == 3, "halve_quartz(6) must be 3"
    assert utils.halve_quartz(5) == 2, "halve_quartz(5) must be 2"
    return True
