import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-076-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-076-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-076-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-076-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.shout_feather('ab') == 'AB', "shout_feather('ab') must be 'AB'"
    utils = _load(workdir, 'utils')
    assert utils.clamp_feather(7) == 7, "clamp_feather(7) must be 7"
    assert utils.clamp_feather(20) == 10, "clamp_feather(20) must be 10"
    return True
