import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-033' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def power_quarry(' in text, 'power_quarry function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-033' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def increment_quarry(' in otext, 'increment_quarry function missing'
    feature = _load(workdir, 'feature')
    assert feature.power_quarry(2, 3) == 8, "power_quarry(2, 3) must be 8"
    assert feature.power_quarry(5, 0) == 1, "power_quarry(5, 0) must be 1"
    ops = _load(workdir, 'ops')
    assert ops.increment_quarry(4) == 5, "increment_quarry(4) must be 5"
    assert ops.increment_quarry(-1) == 0, "increment_quarry(-1) must be 0"
    return True
