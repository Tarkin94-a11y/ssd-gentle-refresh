import math
import statistics

def classify(before, avg, p5, limit, avg_only=False):
    if not before or not avg or not limit or (p5 is None and not avg_only):
        return 'unknown'
    if avg >= limit and (avg_only or p5 >= .6 * limit):
        return 'recovered'
    if avg > before*1.05:
        return 'improved'
    return 'regressed' if avg < before*.95 else 'slow'


def trend12(rows):
    if not rows:
        return None
    first = rows[0]
    if not first.get('identity') or not first.get('block') or not first.get('avg') or first.get('busy'):
        return None
    match = [r for r in rows[1:] if r.get('identity') == first['identity']
             and r.get('block') == first.get('block') and not r.get('busy')
             and r.get('avg') and first['ts'] > r['ts']]
    if not match:
        return None
    base = max(match, key=lambda row: row['avg'])
    pct = round((1 - first['avg']/base['avg'])*100, 1)
    return dict(pct=pct, days=(first['ts']-base['ts'])//86400, reference=base['avg'],
                current=first['avg'], repeated=bool(pct>=30 and len(match)>1
                    and match[0]['avg'] <= base['avg']*.7 and first['ts']-match[0]['ts'] >= 3600))


def response12(ratios):
    valid = [v for v in ratios if math.isfinite(v) and v > 0]
    if len(valid) < 3:
        return None
    median = statistics.median(valid[-10:])
    return {'samples': min(len(valid), 10), 'gain': round((median-1)*100, 1),
            'action': 'pause' if median < 1.1 else 'continue'}
