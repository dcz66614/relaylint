import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-068' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def absolute_haven(' in text, 'absolute_haven function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-068' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def last_haven(' in otext, 'last_haven function missing'
    feature = _load(workdir, 'feature')
    assert feature.absolute_haven(-3) == 3, "absolute_haven(-3) must be 3"
    assert feature.absolute_haven(2) == 2, "absolute_haven(2) must be 2"
    ops = _load(workdir, 'ops')
    assert ops.last_haven([5, 6]) == 6, "last_haven([5, 6]) must be 6"
    assert ops.last_haven(['a']) == 'a', "last_haven(['a']) must be 'a'"
    return True
