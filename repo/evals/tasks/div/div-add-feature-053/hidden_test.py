import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-053' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def square_ember(' in text, 'square_ember function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-053' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def reverse_ember(' in otext, 'reverse_ember function missing'
    feature = _load(workdir, 'feature')
    assert feature.square_ember(3) == 9, "square_ember(3) must be 9"
    assert feature.square_ember(-2) == 4, "square_ember(-2) must be 4"
    ops = _load(workdir, 'ops')
    assert ops.reverse_ember('abc') == 'cba', "reverse_ember('abc') must be 'cba'"
    assert ops.reverse_ember('') == '', "reverse_ember('') must be ''"
    return True
