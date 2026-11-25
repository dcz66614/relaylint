import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-078' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def decrement_jasper(' in text, 'decrement_jasper function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-078' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def maximum_jasper(' in otext, 'maximum_jasper function missing'
    feature = _load(workdir, 'feature')
    assert feature.decrement_jasper(4) == 3, "decrement_jasper(4) must be 3"
    assert feature.decrement_jasper(0) == -1, "decrement_jasper(0) must be -1"
    ops = _load(workdir, 'ops')
    assert ops.maximum_jasper([1, 9]) == 9, "maximum_jasper([1, 9]) must be 9"
    assert ops.maximum_jasper([3]) == 3, "maximum_jasper([3]) must be 3"
    return True
