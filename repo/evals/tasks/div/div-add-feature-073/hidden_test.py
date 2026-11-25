import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-073' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def increment_inlet(' in text, 'increment_inlet function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-073' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def total_inlet(' in otext, 'total_inlet function missing'
    feature = _load(workdir, 'feature')
    assert feature.increment_inlet(4) == 5, "increment_inlet(4) must be 5"
    assert feature.increment_inlet(-1) == 0, "increment_inlet(-1) must be 0"
    ops = _load(workdir, 'ops')
    assert ops.total_inlet([1, 2, 3]) == 6, "total_inlet([1, 2, 3]) must be 6"
    assert ops.total_inlet([]) == 0, "total_inlet([]) must be 0"
    return True
