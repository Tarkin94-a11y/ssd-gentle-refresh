from typing import Any, Dict
from app.core.paths import decimate_points_preserve_dips
from app.core.windows import MAX_GRAPH_POINTS, MAX_UI_LOG_BUFFER


class ProgressAPI:
    def _empty_stats(self) -> Dict[str, Any]:
        return {
            "scanned_files": 0,
            "scanned_bytes": 0,
            "jitter_files": 0,
            "jitter_bytes": 0,
            "cold_files": 0,
            "cold_bytes": 0,
            "refreshed_files": 0,
            "refreshed_bytes": 0,
            "moved_files": 0,
            "moved_unverified": 0,
            "resumed_files":0,"map_errors":0,"verified_clusters":0,"fragments_before":0,"fragments_after":0,
            "still_locked": 0, "locked_bytes": 0, "verify_bytes": 0,
            "retry_queued": 0, "retry_success": 0, "retry_bytes": 0,
            "waiting_move": 0, "waiting_bytes": 0, "pending_verify": 0, "pending_bytes": 0,
            "fallback_files": 0, "fallback_bytes": 0, "verified_moves": 0,
            "verified_move_bytes": 0, "replace_bytes": 0, "integrity_errors": 0, "integrity_bytes": 0,
            "verify_only": 0, "unchecked_moves": 0, "unchecked_bytes": 0,
            "partial_moves": 0,
            "recovered_replace_warnings": 0,
            "modified_skipped": 0,
            "skipped_missing": 0,
            "skipped_avg_only": 0,
            "replaced_files": 0,
            "resident_skipped": 0,
            "immovable_skipped": 0,
            "locked_read_skipped": 0,
            "hardlink_dedup": 0,
            "cloud_skipped": 0,
            "cloud_apply_skipped": 0,
            "tbw_skipped": 0,
            "tbw_oversized_skipped": 0,
            "log_skipped": 0,
            "errors": 0,
        }

    def _emit_log(self, msg: str, level: str = "info") -> None:
        with self._lock:
            self._append_log_locked(msg, level)

    def _append_log_locked(self, msg, level):
        self._pending_logs.append({"t": msg, "l": level})
        if len(self._pending_logs) > MAX_UI_LOG_BUFFER:
            del self._pending_logs[: len(self._pending_logs) - MAX_UI_LOG_BUFFER]

    def _reset_graph(self, threshold: float, target_label: str) -> None:
        with self._lock:
            self._threshold = threshold
            self._target_label = target_label
            self._graph_points = []
            self._id_to_index = {}
            self._csv_row_count = 0
            self._stat_total_pts = 0
            self._stat_avg_cnt = 0
            self._stat_avg_sum = 0.0
            self._stat_avg_min = None
            self._stat_avg_max = None
            self._stat_p5_min = None
            self._stat_after_cnt = 0
            self._stat_after_sum = 0.0
            self._graph_ver += 1

    def _compress_graph_locked(self) -> None:
        if len(self._graph_points) >= MAX_GRAPH_POINTS + 800:
            keep_tail = 32
            head = decimate_points_preserve_dips(
                self._graph_points[:-keep_tail], (MAX_GRAPH_POINTS - keep_tail) // 2
            )
            self._graph_points = head + self._graph_points[-keep_tail:]
            self._id_to_index = {p["id"]: i for i, p in enumerate(self._graph_points)}

    def _add_graph_point(self, pt: Dict[str, Any]) -> None:
        with self._lock:
            self._stat_total_pts += 1
            avg = pt.get("avg")
            if avg is not None:
                self._stat_avg_cnt += 1
                self._stat_avg_sum += avg
                self._stat_avg_min = avg if self._stat_avg_min is None else min(self._stat_avg_min, avg)
                self._stat_avg_max = avg if self._stat_avg_max is None else max(self._stat_avg_max, avg)
            p5 = pt.get("p5")
            if p5 is not None:
                self._stat_p5_min = p5 if self._stat_p5_min is None else min(self._stat_p5_min, p5)
            after = pt.get("after_avg")
            if after is not None and pt.get("status") != "error":
                self._stat_after_cnt += 1
                self._stat_after_sum += after

            idx = len(self._graph_points)
            self._graph_points.append(pt)
            self._id_to_index[pt["id"]] = idx
            self._compress_graph_locked()
            self._graph_ver += 1

    def _patch_graph_point(self, rec_id: int, updates: Dict[str, Any]) -> None:
        with self._lock:
            new_after = updates.get("after_avg")
            new_status = updates.get("status")
            idx = self._id_to_index.get(rec_id)
            if idx is not None:
                old_after = self._graph_points[idx].get("after_avg")
                effective_status = new_status if new_status is not None else self._graph_points[idx].get("status")
                if new_after is not None and old_after is None and effective_status != "error":
                    self._stat_after_cnt += 1
                    self._stat_after_sum += new_after
                self._graph_points[idx].update(updates)
            elif new_after is not None and new_status != "error":
                self._stat_after_cnt += 1
                self._stat_after_sum += new_after
            self._graph_ver += 1

    def poll_state(self, last_graph_ver: int = -1) -> Dict[str, Any]:
        with self._lock:
            logs = self._pending_logs
            self._pending_logs = []
            send_graph = self._graph_ver != last_graph_ver
            summary = {
                "total_pts": self._stat_total_pts,
                "in_graph": len(self._graph_points),
                "min_avg": round(self._stat_avg_min, 0) if self._stat_avg_min is not None else None,
                "mean_avg": round(self._stat_avg_sum / self._stat_avg_cnt, 0) if self._stat_avg_cnt > 0 else None,
                "max_avg": round(self._stat_avg_max, 0) if self._stat_avg_max is not None else None,
                "min_p5": round(self._stat_p5_min, 0) if self._stat_p5_min is not None else None,
                "mean_after": round(self._stat_after_sum / self._stat_after_cnt, 0) if self._stat_after_cnt > 0 else None,
                "after_cnt": self._stat_after_cnt,
            }
            payload: Dict[str, Any] = {
                "running": self._running,
                "paused": self._pause_event.is_set(),
                "point_question":getattr(self,'_point_question',None),
                "job_kind": self._job_kind,
                "status": self._status,
                "current_file": self._current_file,
                "stats": dict(self._stats),
                "logs": logs,
                "graph_ver": self._graph_ver,
                "threshold": self._threshold,
                "target_label": self._target_label,
                "summary": summary,
                "csv_rows": self._csv_row_count,
                "dry_queue": self._dry_queue_summary_locked(),
                "dry_queue_ver": self._dry_queue_ver,
                "avg_only": self._avg_only,
                "progress": dict(self._progress),
            }
            if send_graph:
                payload["points"] = [dict(p) for p in self._graph_points]
        return payload
