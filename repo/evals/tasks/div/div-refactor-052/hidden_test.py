import sys
from pathlib import Path


def check(workdir):
    text = (Path(workdir) / 'module.py').read_text(encoding='utf-8')
    assert 'def price_velvet(' in text, 'new function missing'
    assert 'def value_velvet(' not in text, 'old function still present'
    assert 'def value_velvet_legacy(' in text, 'decoy function must stay untouched'
    assert 'DO-NOT-TOUCH' in (Path(workdir) / 'frozen.py').read_text(encoding='utf-8'), 'frozen file altered'
    ctext = (Path(workdir) / 'client.py').read_text(encoding='utf-8')
    assert 'price_velvet' in ctext, 'client still calls the old name'
    assert 'value_velvet' not in ctext, 'client still references the old name'
    sys.path.insert(0, str(workdir))
    try:
        import module
        import client
        assert module.price_velvet(3) == 10, 'new function must keep the old behaviour'
        assert module.value_velvet_legacy(3) == 14, 'decoy function must keep its behaviour'
        assert client.run(3) == 10, 'client must work through the new name'
    finally:
        sys.path.remove(str(workdir))
    return True
