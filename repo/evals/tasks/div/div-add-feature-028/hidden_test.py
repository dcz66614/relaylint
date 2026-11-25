import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-028' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def average_orchard(' in text, 'average_orchard function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-028' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def negate_orchard(' in otext, 'negate_orchard function missing'
    feature = _load(workdir, 'feature')
    assert feature.average_orchard(2, 4) == 3, "average_orchard(2, 4) must be 3"
    assert feature.average_orchard(1, 2) == 1, "average_orchard(1, 2) must be 1"
    ops = _load(workdir, 'ops')
    assert ops.negate_orchard(3) == -3, "negate_orchard(3) must be -3"
    assert ops.negate_orchard(0) == 0, "negate_orchard(0) must be 0"
    return True
