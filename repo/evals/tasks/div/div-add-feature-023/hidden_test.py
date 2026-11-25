import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-023' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def minimum_meadow(' in text, 'minimum_meadow function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-023' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def cube_meadow(' in otext, 'cube_meadow function missing'
    feature = _load(workdir, 'feature')
    assert feature.minimum_meadow(2, 5) == 2, "minimum_meadow(2, 5) must be 2"
    assert feature.minimum_meadow(7, 1) == 1, "minimum_meadow(7, 1) must be 1"
    ops = _load(workdir, 'ops')
    assert ops.cube_meadow(2) == 8, "cube_meadow(2) must be 8"
    assert ops.cube_meadow(0) == 0, "cube_meadow(0) must be 0"
    return True
