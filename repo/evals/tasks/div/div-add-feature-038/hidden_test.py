import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-038' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def modulo_summit(' in text, 'modulo_summit function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-038' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def decrement_summit(' in otext, 'decrement_summit function missing'
    feature = _load(workdir, 'feature')
    assert feature.modulo_summit(7, 3) == 1, "modulo_summit(7, 3) must be 1"
    assert feature.modulo_summit(4, 2) == 0, "modulo_summit(4, 2) must be 0"
    ops = _load(workdir, 'ops')
    assert ops.decrement_summit(4) == 3, "decrement_summit(4) must be 3"
    assert ops.decrement_summit(0) == -1, "decrement_summit(0) must be -1"
    return True
