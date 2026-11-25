import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-048' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def repeat_delta(' in text, 'repeat_delta function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-048' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def lower_delta(' in otext, 'lower_delta function missing'
    feature = _load(workdir, 'feature')
    assert feature.repeat_delta('ab', 2) == 'abab', "repeat_delta('ab', 2) must be 'abab'"
    assert feature.repeat_delta('x', 0) == '', "repeat_delta('x', 0) must be ''"
    ops = _load(workdir, 'ops')
    assert ops.lower_delta('AB') == 'ab', "lower_delta('AB') must be 'ab'"
    assert ops.lower_delta('') == '', "lower_delta('') must be ''"
    return True
