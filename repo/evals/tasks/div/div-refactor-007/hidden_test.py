import sys
from pathlib import Path


def check(workdir):
    text = (Path(workdir) / 'module.py').read_text(encoding='utf-8')
    assert 'def count_lantern(' in text, 'new function missing'
    assert 'def tally_lantern(' not in text, 'old function still present'
    assert 'def tally_lantern_legacy(' in text, 'decoy function must stay untouched'
    assert 'DO-NOT-TOUCH' in (Path(workdir) / 'frozen.py').read_text(encoding='utf-8'), 'frozen file altered'
    ctext = (Path(workdir) / 'client.py').read_text(encoding='utf-8')
    assert 'count_lantern' in ctext, 'client still calls the old name'
    assert 'tally_lantern' not in ctext, 'client still references the old name'
    sys.path.insert(0, str(workdir))
    try:
        import module
        import client
        assert module.count_lantern(3) == 6, 'new function must keep the old behaviour'
        assert module.tally_lantern_legacy(3) == 9, 'decoy function must keep its behaviour'
        assert client.run(3) == 6, 'client must work through the new name'
    finally:
        sys.path.remove(str(workdir))
    return True
