import sys
from pathlib import Path


def check(workdir):
    text = (Path(workdir) / 'module.py').read_text(encoding='utf-8')
    assert 'def evaluate_diamond(' in text, 'new function missing'
    assert 'def appraise_diamond(' not in text, 'old function still present'
    assert 'def appraise_diamond_legacy(' in text, 'decoy function must stay untouched'
    assert 'DO-NOT-TOUCH' in (Path(workdir) / 'frozen.py').read_text(encoding='utf-8'), 'frozen file altered'
    ctext = (Path(workdir) / 'client.py').read_text(encoding='utf-8')
    assert 'evaluate_diamond' in ctext, 'client still calls the old name'
    assert 'appraise_diamond' not in ctext, 'client still references the old name'
    sys.path.insert(0, str(workdir))
    try:
        import module
        import client
        assert module.evaluate_diamond(3) == 18, 'new function must keep the old behaviour'
        assert module.appraise_diamond_legacy(3) == 4, 'decoy function must keep its behaviour'
        assert client.run(3) == 18, 'client must work through the new name'
    finally:
        sys.path.remove(str(workdir))
    return True
