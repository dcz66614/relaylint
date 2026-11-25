import importlib.util
from pathlib import Path


def _load(workdir, name):
    spec = importlib.util.spec_from_file_location(name, Path(workdir) / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(workdir):
    text = (Path(workdir) / 'app.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-046-A' in text, 'fix marker A missing'
    assert 'BUG:DIV-046-A' not in text, 'bug marker A still present'
    utext = (Path(workdir) / 'utils.py').read_text(encoding='utf-8')
    assert 'FIXED:DIV-046-B' in utext, 'fix marker B missing'
    assert 'BUG:DIV-046-B' not in utext, 'bug marker B still present'
    app = _load(workdir, 'app')
    assert app.combine_zephyr(2, 3) == 5, "combine_zephyr(2, 3) must be 5"
    assert app.combine_zephyr(0, 0) == 0, "combine_zephyr(0, 0) must be 0"
    utils = _load(workdir, 'utils')
    assert utils.maximum_zephyr([1, 9]) == 9, "maximum_zephyr([1, 9]) must be 9"
    assert utils.maximum_zephyr([3]) == 3, "maximum_zephyr([3]) must be 3"
    return True
