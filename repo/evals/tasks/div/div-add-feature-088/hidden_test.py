import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-088' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def upper_lagoon(' in text, 'upper_lagoon function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-088' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def count_even_lagoon(' in otext, 'count_even_lagoon function missing'
    feature = _load(workdir, 'feature')
    assert feature.upper_lagoon('ab') == 'AB', "upper_lagoon('ab') must be 'AB'"
    assert feature.upper_lagoon('a1') == 'A1', "upper_lagoon('a1') must be 'A1'"
    ops = _load(workdir, 'ops')
    assert ops.count_even_lagoon([1, 2, 3, 4]) == 2, "count_even_lagoon([1, 2, 3, 4]) must be 2"
    assert ops.count_even_lagoon([1, 3]) == 0, "count_even_lagoon([1, 3]) must be 0"
    return True
