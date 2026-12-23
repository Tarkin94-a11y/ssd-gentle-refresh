"""Read-only SSD calibration. Reuse complete scans, never create benchmark files."""
import math
import statistics
import time


def link_key(d):
    return [str(d.get(k) or "").strip().upper() for k in
            ("model", "serial", "bus_type", "pcie_cur_gen", "pcie_cur_width")]


def calibrated(samples, block, device, peak, loaded=False):
    """Use one sample per file. Cap unusually fast medians by active PCIe lanes."""
    if loaded or (peak is not None and peak >= 60) or (device.get('temp_c') or 0)>=60 or not 1 <= block <= 256:
        return None
    speeds = sorted(v for n, v in samples if n >= max(32, block * 3) * 2**20
                    and isinstance(v, (int, float)) and math.isfinite(v) and 5 < v < 100000)
    if len(speeds) < 7:
        return None
    med = statistics.median(speeds)
    mad = statistics.median(abs(v - med) for v in speeds)
    if mad > med * .25 or speeds[len(speeds) * 3 // 4] > 1.65 * med:
        return None
    reference = speeds[int(.9 * (len(speeds) - 1))]
    avg = med * .5
    bus = str(device.get("bus_type", "")).upper()
    if bus in ("SATA", "ATA"):
        avg = min(avg, 280)
    gen, width = device.get("pcie_cur_gen"), device.get("pcie_cur_width")
    if bus not in ("USB", "ATA", "SATA") and gen in range(1, 7) and width in (1, 2, 4, 8, 12, 16, 32):
        avg = min(avg, (0, 100, 200, 400, 800, 1600, 3200)[int(gen)] * width)
    avg = max(1, round(avg))
    return dict(avg=avg, p5=round(.6 * avg, 1), reference=round(reference),
                median=round(med), count=len(speeds), block=block, key=link_key(device),
                peak=peak, ts=int(time.time()))


def valid_profile(profile, device, block, now):
    if not isinstance(profile,dict) or not all(isinstance(profile.get(k),(float,int)) and math.isfinite(profile[k])
        for k in ('block','count','median','avg','p5','ts','reference')) or not 0 <= now - profile["ts"] <= 30 * 86400:
        return False
    if profile["block"] != block or profile.get("key") != link_key(device) or profile["p5"]!=round(profile["avg"]*.6,1):
        return False
    return (any(profile["key"][:2]) and profile["count"] >= 7 and
            0 < profile["avg"] <= 50000 and (device.get("temp_c") or 0) < 60)
