import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-058' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def cube_falcon(' in text, 'cube_falcon function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-058' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def length_falcon(' in otext, 'length_falcon function missing'
    feature = _load(workdir, 'feature')
    assert feature.cube_falcon(2) == 8, "cube_falcon(2) must be 8"
    assert feature.cube_falcon(-1) == -1, "cube_falcon(-1) must be -1"
    ops = _load(workdir, 'ops')
    assert ops.length_falcon([1, 2, 3]) == 3, "length_falcon([1, 2, 3]) must be 3"
    assert ops.length_falcon([]) == 0, "length_falcon([]) must be 0"
    return True
