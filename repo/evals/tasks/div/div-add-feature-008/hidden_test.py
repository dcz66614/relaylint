import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-008' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def multiply_parcel(' in text, 'multiply_parcel function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-008' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def triple_parcel(' in otext, 'triple_parcel function missing'
    feature = _load(workdir, 'feature')
    assert feature.multiply_parcel(2, 3) == 6, "multiply_parcel(2, 3) must be 6"
    assert feature.multiply_parcel(0, 5) == 0, "multiply_parcel(0, 5) must be 0"
    ops = _load(workdir, 'ops')
    assert ops.triple_parcel(3) == 9, "triple_parcel(3) must be 9"
    assert ops.triple_parcel(0) == 0, "triple_parcel(0) must be 0"
    return True
