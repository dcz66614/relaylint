import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-063' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def negate_grove(' in text, 'negate_grove function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-063' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def first_grove(' in otext, 'first_grove function missing'
    feature = _load(workdir, 'feature')
    assert feature.negate_grove(3) == -3, "negate_grove(3) must be -3"
    assert feature.negate_grove(0) == 0, "negate_grove(0) must be 0"
    ops = _load(workdir, 'ops')
    assert ops.first_grove([5, 6]) == 5, "first_grove([5, 6]) must be 5"
    assert ops.first_grove(['a']) == 'a', "first_grove(['a']) must be 'a'"
    return True
