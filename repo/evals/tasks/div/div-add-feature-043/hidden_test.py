import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-043' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def concat_canyon(' in text, 'concat_canyon function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-043' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def upper_canyon(' in otext, 'upper_canyon function missing'
    feature = _load(workdir, 'feature')
    assert feature.concat_canyon('ab', 'cd') == 'abcd', "concat_canyon('ab', 'cd') must be 'abcd'"
    assert feature.concat_canyon('', 'x') == 'x', "concat_canyon('', 'x') must be 'x'"
    ops = _load(workdir, 'ops')
    assert ops.upper_canyon('ab') == 'AB', "upper_canyon('ab') must be 'AB'"
    assert ops.upper_canyon('') == '', "upper_canyon('') must be ''"
    return True
