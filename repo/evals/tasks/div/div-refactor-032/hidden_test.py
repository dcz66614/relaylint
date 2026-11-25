import sys
from pathlib import Path


def check(workdir):
    text = (Path(workdir) / 'module.py').read_text(encoding='utf-8')
    assert 'def extract_rocket(' in text, 'new function missing'
    assert 'def derive_rocket(' not in text, 'old function still present'
    assert 'def derive_rocket_legacy(' in text, 'decoy function must stay untouched'
    assert 'DO-NOT-TOUCH' in (Path(workdir) / 'frozen.py').read_text(encoding='utf-8'), 'frozen file altered'
    ctext = (Path(workdir) / 'client.py').read_text(encoding='utf-8')
    assert 'extract_rocket' in ctext, 'client still calls the old name'
    assert 'derive_rocket' not in ctext, 'client still references the old name'
    sys.path.insert(0, str(workdir))
    try:
        import module
        import client
        assert module.extract_rocket(3) == -3, 'new function must keep the old behaviour'
        assert module.derive_rocket_legacy(3) == 18, 'decoy function must keep its behaviour'
        assert client.run(3) == -3, 'client must work through the new name'
    finally:
        sys.path.remove(str(workdir))
    return True
