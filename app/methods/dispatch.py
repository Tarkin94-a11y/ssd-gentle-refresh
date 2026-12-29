"""Select once per job after backend normalization, before processing files."""
from app.core.windows import MoveSafetyStop
from app.methods.v1_replace import V1Replace
from app.methods.v2_hybrid import V2Hybrid
from app.methods.v3_move import V3Move
from app.methods.v4_system import V4System


def route_move12(method, links, path, policy=None):
    """Compatibility entry point for callers using the original method names."""
    strategy = V4System if method == 'safe' else refresh_strategy({'method': method})
    return strategy.prefers_move(links, path, policy)


def refresh_strategy(cfg):
    method = cfg['method']
    options = cfg.get('x20') or {}
    if options.get('safe') or options.get('selective'):
        if method != 'move':
            raise MoveSafetyStop('Protected refresh requires NTFS Move')
        return V4System if options.get('safe') else V3Move
    if method == 'replace':
        return V1Replace
    if method == 'hybrid':
        return V2Hybrid
    if method == 'move':
        return V3Move
    raise MoveSafetyStop('Unknown refresh method')
