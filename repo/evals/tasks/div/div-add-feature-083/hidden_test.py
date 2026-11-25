import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-083' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def reverse_kettle(' in text, 'reverse_kettle function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-083' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def minimum_kettle(' in otext, 'minimum_kettle function missing'
    feature = _load(workdir, 'feature')
    assert feature.reverse_kettle('abc') == 'cba', "reverse_kettle('abc') must be 'cba'"
    assert feature.reverse_kettle('') == '', "reverse_kettle('') must be ''"
    ops = _load(workdir, 'ops')
    assert ops.minimum_kettle([1, 9]) == 1, "minimum_kettle([1, 9]) must be 1"
    assert ops.minimum_kettle([3]) == 3, "minimum_kettle([3]) must be 3"
    return True
