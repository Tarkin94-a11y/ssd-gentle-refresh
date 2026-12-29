from app.core.policy import is_system_move_path, policy_path
from app.core.windows import _tr

def route_move12(method,links,path,policy=None):
    return method in ("move","safe") or (method == "hybrid" and
            (links > 1 or is_system_move_path(policy_path(path,policy))))


def hybrid_report(stats,lang):
    fields = [
        ("V1 Replace + SHA","V1 Replace + SHA","replaced_files","replace_bytes"),
        ("Move + SHA","Move + SHA","verified_moves","verified_move_bytes"),
        ("Move bez SHA","Move without SHA","unchecked_moves","unchecked_bytes"),
        ("Náhradní Move (včetně čekajících)","Fallback Move incl. pending","fallback_files","fallback_bytes"),
        ("Dokončeno ve druhém průchodu","Completed in second pass","retry_success","retry_bytes"),
        ("Ověřeno bez zápisu","Verified without writing","verify_only","verify_bytes"),
        ("Čeká na SHA","Awaiting SHA","pending_verify","pending_bytes"),
        ("Čeká na Move","Waiting for Move","waiting_move","waiting_bytes"),
        ("Nedostupné po pokusech","Still locked","still_locked","locked_bytes"),
        ("Neshoda SHA","SHA mismatch","integrity_errors","integrity_bytes"),
    ]
    return [(_tr(lang,cs,en),stats.get(c,0),stats.get(b,0)/2**30) for cs,en,c,b in fields
            if stats.get("move_mode")=="V2" or c not in ("replaced_files","fallback_files","waiting_move")]
