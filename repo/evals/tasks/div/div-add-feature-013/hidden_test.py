import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-013' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def subtract_beacon(' in text, 'subtract_beacon function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-013' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def halve_beacon(' in otext, 'halve_beacon function missing'
    feature = _load(workdir, 'feature')
    assert feature.subtract_beacon(5, 2) == 3, "subtract_beacon(5, 2) must be 3"
    assert feature.subtract_beacon(1, 1) == 0, "subtract_beacon(1, 1) must be 0"
    ops = _load(workdir, 'ops')
    assert ops.halve_beacon(6) == 3, "halve_beacon(6) must be 3"
    assert ops.halve_beacon(5) == 2, "halve_beacon(5) must be 2"
    return True
