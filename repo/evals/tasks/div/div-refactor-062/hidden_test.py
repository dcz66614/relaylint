import sys
from pathlib import Path


def check(workdir):
    text = (Path(workdir) / 'module.py').read_text(encoding='utf-8')
    assert 'def grade_yarn(' in text, 'new function missing'
    assert 'def score_yarn(' not in text, 'old function still present'
    assert 'def score_yarn_legacy(' in text, 'decoy function must stay untouched'
    assert 'DO-NOT-TOUCH' in (Path(workdir) / 'frozen.py').read_text(encoding='utf-8'), 'frozen file altered'
    ctext = (Path(workdir) / 'client.py').read_text(encoding='utf-8')
    assert 'grade_yarn' in ctext, 'client still calls the old name'
    assert 'score_yarn' not in ctext, 'client still references the old name'
    sys.path.insert(0, str(workdir))
    try:
        import module
        import client
        assert module.grade_yarn(3) == 10, 'new function must keep the old behaviour'
        assert module.score_yarn_legacy(3) == 19, 'decoy function must keep its behaviour'
        assert client.run(3) == 10, 'client must work through the new name'
    finally:
        sys.path.remove(str(workdir))
    return True
