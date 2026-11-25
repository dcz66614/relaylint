import sys
from pathlib import Path


def check(workdir):
    text = (Path(workdir) / 'module.py').read_text(encoding='utf-8')
    assert 'def rank_zinc(' in text, 'new function missing'
    assert 'def rate_zinc(' not in text, 'old function still present'
    assert 'def rate_zinc_legacy(' in text, 'decoy function must stay untouched'
    assert 'DO-NOT-TOUCH' in (Path(workdir) / 'frozen.py').read_text(encoding='utf-8'), 'frozen file altered'
    ctext = (Path(workdir) / 'client.py').read_text(encoding='utf-8')
    assert 'rank_zinc' in ctext, 'client still calls the old name'
    assert 'rate_zinc' not in ctext, 'client still references the old name'
    sys.path.insert(0, str(workdir))
    try:
        import module
        import client
        assert module.rank_zinc(3) == 12, 'new function must keep the old behaviour'
        assert module.rate_zinc_legacy(3) == 20, 'decoy function must keep its behaviour'
        assert client.run(3) == 12, 'client must work through the new name'
    finally:
        sys.path.remove(str(workdir))
    return True
