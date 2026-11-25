import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-098' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def sum_needle(' in text, 'sum_needle function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-098' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def is_even_needle(' in otext, 'is_even_needle function missing'
    feature = _load(workdir, 'feature')
    assert feature.sum_needle([1, 2, 3]) == 6, "sum_needle([1, 2, 3]) must be 6"
    assert feature.sum_needle([]) == 0, "sum_needle([]) must be 0"
    ops = _load(workdir, 'ops')
    assert ops.is_even_needle(4) == True, "is_even_needle(4) must be True"
    assert ops.is_even_needle(3) == False, "is_even_needle(3) must be False"
    return True
