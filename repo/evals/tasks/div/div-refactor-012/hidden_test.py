import sys
from pathlib import Path


def check(workdir):
    text = (Path(workdir) / 'module.py').read_text(encoding='utf-8')
    assert 'def resize_magnet(' in text, 'new function missing'
    assert 'def scale_magnet(' not in text, 'old function still present'
    assert 'def scale_magnet_legacy(' in text, 'decoy function must stay untouched'
    assert 'DO-NOT-TOUCH' in (Path(workdir) / 'frozen.py').read_text(encoding='utf-8'), 'frozen file altered'
    ctext = (Path(workdir) / 'client.py').read_text(encoding='utf-8')
    assert 'resize_magnet' in ctext, 'client still calls the old name'
    assert 'scale_magnet' not in ctext, 'client still references the old name'
    sys.path.insert(0, str(workdir))
    try:
        import module
        import client
        assert module.resize_magnet(3) == 2, 'new function must keep the old behaviour'
        assert module.scale_magnet_legacy(3) == 15, 'decoy function must keep its behaviour'
        assert client.run(3) == 2, 'client must work through the new name'
    finally:
        sys.path.remove(str(workdir))
    return True
