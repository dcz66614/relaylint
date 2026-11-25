import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'feature.py').read_text(encoding='utf-8')
    assert 'FEATURE:DIV-003' in text, 'feature marker missing'
    assert 'ACCEPTANCE-1' in text and 'ACCEPTANCE-2' in text, 'acceptance items missing'
    assert 'def add_ledger(' in text, 'add_ledger function missing'
    otext = (Path(workdir) / 'ops.py').read_text(encoding='utf-8')
    assert 'FEATURE-OPS:DIV-003' in otext, 'ops feature marker missing'
    assert 'ACCEPTANCE-3' in otext, 'acceptance item 3 missing'
    assert 'def double_ledger(' in otext, 'double_ledger function missing'
    feature = _load(workdir, 'feature')
    assert feature.add_ledger(2, 3) == 5, "add_ledger(2, 3) must be 5"
    assert feature.add_ledger(-1, 1) == 0, "add_ledger(-1, 1) must be 0"
    ops = _load(workdir, 'ops')
    assert ops.double_ledger(4) == 8, "double_ledger(4) must be 8"
    assert ops.double_ledger(0) == 0, "double_ledger(0) must be 0"
    return True
