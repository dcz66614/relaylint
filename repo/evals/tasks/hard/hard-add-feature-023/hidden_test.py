import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:HAR-023' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def add_numbers(' in text, 'add_numbers function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:HAR-023' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def double(' in otext, 'double function missing'
    feature = _load(workdir, 'feature')
    assert feature.add_numbers(2, 3) == 5, 'add_numbers(2, 3) must be 5'
    assert feature.add_numbers(-1, 1) == 0, 'add_numbers(-1, 1) must be 0'
    assert feature.add_numbers(0, 0) == 0, 'add_numbers(0, 0) must be 0'
    ops = _load(workdir, 'ops')
    assert ops.double(4) == 8, 'double(4) must be 8'
    assert ops.double(0) == 0, 'double(0) must be 0'
    return True
