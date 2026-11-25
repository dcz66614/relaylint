import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-093' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def sort_marble(' in text, 'sort_marble function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-093' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def join_marble(' in otext, 'join_marble function missing'
    feature = _load(workdir, 'feature')
    assert feature.sort_marble([3, 1, 2]) == [1, 2, 3], "sort_marble([3, 1, 2]) must be [1, 2, 3]"
    assert feature.sort_marble([]) == [], "sort_marble([]) must be []"
    ops = _load(workdir, 'ops')
    assert ops.join_marble(['a', 'b']) == 'a b', "join_marble(['a', 'b']) must be 'a b'"
    assert ops.join_marble([]) == '', "join_marble([]) must be ''"
    return True
