from app.core.ntfs import move_write_bytes
from app.core.policy import is_system_move_path, policy_path
from app.core.windows import (
    ERROR_ACCESS_DENIED, ERROR_FILENAME_EXCED_RANGE, ERROR_INVALID_NAME, ERROR_LOCK_VIOLATION,
    ERROR_SHARING_VIOLATION, InsufficientSpaceError, _tr,
)
from app.methods.v1_replace import V1Replace


class V2Hybrid:
    label = 'V2'
    supports_move = True
    hybrid = True

    @staticmethod
    def prefers_move(links, path, policy=None):
        return links > 1 or is_system_move_path(policy_path(path, policy))

    @staticmethod
    def apply(run, progress):
        file = run.current_file
        if file.prefer_move:
            return run.move_candidate(progress)
        # A failed volume check must not qualify as a failed copy.
        V1Replace.prepare_copy(run)
        try:
            return V1Replace.copy(run, progress)
        except (OSError, InsufficientSpaceError) as exc:
            if not run.cfg.get('hybrid_fallback', True) or run.vol_ctx is None:
                raise
            if not isinstance(exc, InsufficientSpaceError) and getattr(exc, 'winerror', None) not in (
                ERROR_ACCESS_DENIED, ERROR_SHARING_VIOLATION, ERROR_LOCK_VIOLATION,
                ERROR_INVALID_NAME, ERROR_FILENAME_EXCED_RANGE,
            ):
                raise

        needed = move_write_bytes(file.file_size, run.vol_ctx)
        remaining = run.max_write_bytes - run.stats['refreshed_bytes']
        if needed > remaining:
            run.tbw_limit_reached = True
            run.stats['tbw_skipped'] += 1
            row = file.cur_pt_id if file.cur_pt_id is not None else run.alloc_pt_id()
            run.write_csv_row(row, file.cum_gib, file.size_mib, file.avg_mb, file.p5_mb,
                              None, "skipped_tbw", "V2 fallback", file.clean_path)
            file.file_csv_written = True
            run.emit(_tr(run.lang,
                f"[TBW LIMIT - FALLBACK PŘESKOČEN] {needed / 2**30:.2f} GiB pro NTFS Move se nevejde do zbývajících {max(0, remaining) / 2**30:.2f} GiB (ponecháno ve frontě) | {file.clean_path}\n",
                f"[TBW LIMIT - FALLBACK SKIPPED] {needed / 2**30:.2f} GiB for NTFS Move does not fit in remaining {max(0, remaining) / 2**30:.2f} GiB (kept in queue) | {file.clean_path}\n"), "warn")
            return False
        return run.move_candidate(progress)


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
