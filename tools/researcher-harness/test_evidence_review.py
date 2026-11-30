#!/usr/bin/env python3
"""Regression controls on an actual inspected and coordinator-reviewed research packet.

Usage: python test_evidence_review.py INSPECTION.json DECISIONS.json
The inputs are disposable private local outputs, never committed to public Git.
"""
import copy
import sys
from evidence_review import confirm, digest, read_json


def check(result, decisions):
    positive = confirm(result, decisions)
    assert positive['Preparation'] == 'coordinator-review-recorded'
    assert positive['Execution'] == 'not-authorized-by-console'
    assert 'Context' in positive
    for label, mutate in (
        ('changed receipt', lambda d: d.update(InspectionSHA256='0' * 64)),
        ('missing scope', lambda d: d.update(Scope='')),
        ('missing evidence review', lambda d: d['Evidence'].pop(next(iter(d['Evidence'])))),
        ('unsupported use', lambda d: next(iter(d['Evidence'].values())).update(Use='unqualified')),
        ('missing reason', lambda d: next(iter(d['Evidence'].values())).update(Reason='')),
        ('injected decision field', lambda d: next(iter(d['Evidence'].values())).update(Text='different')),
    ):
        negative = copy.deepcopy(decisions)
        mutate(negative)
        out = confirm(result, negative)
        assert out['Preparation'] == 'blocked' and 'Context' not in out, label
        print('PASS', label)
    if decisions['PendingNotices']:
        for use in ('affected', 'reconciled'):
            negative = copy.deepcopy(decisions)
            next(iter(negative['PendingNotices'].values())).update(Use=use)
            out = confirm(result, negative)
            assert out['Preparation'] == 'blocked' and 'Context' not in out
            print('PASS pending notice', use)
        negative = copy.deepcopy(decisions)
        negative['PendingNotices'] = {}
        assert confirm(result, negative)['Preparation'] == 'blocked'
        print('PASS missing pending disposition')
    changed = copy.deepcopy(result)
    changed['Inspection']['Task']['Question'] += ' changed'
    changed['InspectionSHA256'] = digest(changed['Inspection'])
    assert confirm(changed, decisions)['Preparation'] == 'blocked'
    print('PASS changed question')
    print('PASS actual reviewed input')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    check(read_json(sys.argv[1]), read_json(sys.argv[2]))
