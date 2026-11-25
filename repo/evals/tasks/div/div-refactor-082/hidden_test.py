import sys
from pathlib import Path


def check(workdir):
    text = (Path(workdir) / 'module.py').read_text(encoding='utf-8')
    assert 'def span_copper(' in text, 'new function missing'
    assert 'def range_copper(' not in text, 'old function still present'
    assert 'def range_copper_legacy(' in text, 'decoy function must stay untouched'
    assert 'DO-NOT-TOUCH' in (Path(workdir) / 'frozen.py').read_text(encoding='utf-8'), 'frozen file altered'
    ctext = (Path(workdir) / 'client.py').read_text(encoding='utf-8')
    assert 'span_copper' in ctext, 'client still calls the old name'
    assert 'range_copper' not in ctext, 'client still references the old name'
    sys.path.insert(0, str(workdir))
    try:
        import module
        import client
        assert module.span_copper(3) == 14, 'new function must keep the old behaviour'
        assert module.range_copper_legacy(3) == 5, 'decoy function must keep its behaviour'
        assert client.run(3) == 14, 'client must work through the new name'
    finally:
        sys.path.remove(str(workdir))
    return True
