import sys
from pathlib import Path


def check(workdir):
    text = (Path(workdir) / 'module.py').read_text(encoding='utf-8')
    assert 'def verify_flint(' in text, 'new function missing'
    assert 'def audit_flint(' not in text, 'old function still present'
    assert 'def audit_flint_legacy(' in text, 'decoy function must stay untouched'
    assert 'DO-NOT-TOUCH' in (Path(workdir) / 'frozen.py').read_text(encoding='utf-8'), 'frozen file altered'
    ctext = (Path(workdir) / 'client.py').read_text(encoding='utf-8')
    assert 'verify_flint' in ctext, 'client still calls the old name'
    assert 'audit_flint' not in ctext, 'client still references the old name'
    sys.path.insert(0, str(workdir))
    try:
        import module
        import client
        assert module.verify_flint(3) == 27, 'new function must keep the old behaviour'
        assert module.audit_flint_legacy(3) == 23, 'decoy function must keep its behaviour'
        assert client.run(3) == 27, 'client must work through the new name'
    finally:
        sys.path.remove(str(workdir))
    return True
