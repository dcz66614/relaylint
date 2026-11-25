import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-018' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def maximum_harbor(' in text, 'maximum_harbor function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-018' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def square_harbor(' in otext, 'square_harbor function missing'
    feature = _load(workdir, 'feature')
    assert feature.maximum_harbor(2, 5) == 5, "maximum_harbor(2, 5) must be 5"
    assert feature.maximum_harbor(7, 1) == 7, "maximum_harbor(7, 1) must be 7"
    ops = _load(workdir, 'ops')
    assert ops.square_harbor(3) == 9, "square_harbor(3) must be 9"
    assert ops.square_harbor(0) == 0, "square_harbor(0) must be 0"
    return True
