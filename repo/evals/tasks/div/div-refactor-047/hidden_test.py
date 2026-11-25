import sys
from pathlib import Path


def check(workdir):
    text = (Path(workdir) / 'module.py').read_text(encoding='utf-8')
    assert 'def estimate_umbrella(' in text, 'new function missing'
    assert 'def reckon_umbrella(' not in text, 'old function still present'
    assert 'def reckon_umbrella_legacy(' in text, 'decoy function must stay untouched'
    assert 'DO-NOT-TOUCH' in (Path(workdir) / 'frozen.py').read_text(encoding='utf-8'), 'frozen file altered'
    ctext = (Path(workdir) / 'client.py').read_text(encoding='utf-8')
    assert 'estimate_umbrella' in ctext, 'client still calls the old name'
    assert 'reckon_umbrella' not in ctext, 'client still references the old name'
    sys.path.insert(0, str(workdir))
    try:
        import module
        import client
        assert module.estimate_umbrella(3) == 103, 'new function must keep the old behaviour'
        assert module.reckon_umbrella_legacy(3) == 11, 'decoy function must keep its behaviour'
        assert client.run(3) == 103, 'client must work through the new name'
    finally:
        sys.path.remove(str(workdir))
    return True
