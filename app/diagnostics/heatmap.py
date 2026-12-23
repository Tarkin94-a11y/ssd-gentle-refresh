"""Paired measurements use file offsets projected onto the original allocation."""
import math
import statistics


def byte_map(rows, extents, cluster, capacity, threshold):
    if not cluster or not capacity or not threshold or not rows or not extents:
        return []
    cells = {}
    i = 0
    for vcn, length, lcn in extents:
        if lcn < 0:
            continue
        lo, hi = vcn*cluster, (vcn+length)*cluster
        while i < len(rows) and rows[i][0]+rows[i][1] <= lo:
            i += 1
        for j in range(i, len(rows)):
            offset, n, speed = rows[j]
            if offset >= hi:
                break
            if speed <= 0 or not math.isfinite(speed):
                continue
            shift = lcn*cluster-lo
            pos = max(offset, lo)+shift
            end = min(capacity, min(offset+n, hi)+shift)
            while pos < end:
                k = pos * 8192 // capacity
                stop = min(end, ((k+1)*capacity+8191)//8192)
                b = stop-pos
                cell = cells.setdefault(k, [0, 0, 0.0])
                cell[0] += b
                cell[1] += b * (speed < threshold)
                cell[2] += b/speed
                pos = stop
    return [[k, *vals] for k, vals in cells.items()]


def aggregate(result, extra, resolution, metric):
    pre = extra.get('bytes12') or []
    post = {r[0]: r[1:] for r in extra.get('post12', [])}
    for k, n, slow, duration in pre:
        if metric in ('after12', 'delta12') and (k not in post or post[k][0] != n):
            continue
        slot = k * resolution // 8192
        total = result.setdefault(slot, [0, 0, 0., 0])
        total[0] += n
        total[1] += slow
        total[2] += duration
        if k in post:
            total[3] += post[k][1]
        yield slot


def map_values(result, resolution, metric):
    cells = [None] * resolution
    for k, (n, slow, duration, post) in result.items():
        value = {'share12': slow*100/n, 'after12': post*100/n,
                 'delta12': (slow-post)*100/n, 'avg12': n/max(duration, 1e-10)}[metric]
        cells[k] = [round(value, 2), 0, n]
    return cells
