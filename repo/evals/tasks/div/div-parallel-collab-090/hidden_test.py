from pathlib import Path


def check(workdir):
    text = (Path(workdir) / 'shared.txt').read_text(encoding='utf-8')
    assert 'ROLE-A-DONE' in text and 'ROLE-B-DONE' in text, 'both roles must contribute'
    assert 'CONFLICT' not in text, 'unresolved conflict marker present'
    assert 'ROLE-C-DONE' not in text, 'role C is not part of this task'
    assert text.index('ROLE-A-DONE') < text.index('ROLE-B-DONE'), 'role A line must come before role B'
    # The contribution lines must name what each role actually implemented,
    # not just carry the markers (FIX-R5: same semantic bar as review-only).
    a_line = next(line for line in text.splitlines() if 'ROLE-A-DONE' in line)
    assert 'dose_yarrow' in a_line, 'role A line must name the function it implemented: dose_yarrow'
    b_line = next(line for line in text.splitlines() if 'ROLE-B-DONE' in line)
    assert 'measure_yarrow' in b_line, 'role B line must name the function it implemented: measure_yarrow'
    return True
