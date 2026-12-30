import base64
import csv
import datetime
import json
import math
import os
import shutil
import uuid
from collections import deque
from pathlib import Path
from typing import Any, Dict, List
from app.core.paths import decimate_points_preserve_dips, load_done_log
from app.core.windows import MAX_GRAPH_POINTS, _tr


class ReportFilesAPI:
    def load_compare_csv(self, csv_path_override: str = "") -> Dict[str, Any]:
        if csv_path_override:
            return dict(ok=False,error=_tr(self._lang,'Vyber CSV v dialogu.','Choose CSV in the file dialog.'))
        dest = ""
        if not dest:
            if self._window is None:
                return {"ok": False, "error": _tr(self._lang, "Okno není připraveno.", "Window is not ready.")}
            try:
                import webview
                dlg_type = getattr(webview, "FileDialog", None)
                open_const = dlg_type.OPEN if dlg_type is not None else webview.OPEN_DIALOG
                res = self._window.create_file_dialog(
                    open_const,
                    file_types=(_tr(self._lang, "CSV tabulka (*.csv)", "CSV spreadsheet (*.csv)"), _tr(self._lang, "Všechny soubory (*.*)", "All files (*.*)")),
                )
                if not res:
                    return {"ok": False, "cancelled": True}
                dest = res if isinstance(res, str) else res[0]
            except Exception as e:
                return {"ok": False, "error": str(e)}

        return self._compare_csv_file(dest)

    def _compare_csv_file(self,dest):
        if not os.path.exists(dest):
            return {"ok": False, "error": _tr(self._lang, f"CSV soubor neexistuje: {dest}", f"CSV file does not exist: {dest}")}

        base_pts: List[Dict[str, Any]] = []
        base_map: Dict[str, float] = {}
        try:
            import stat
            if not stat.S_ISREG(os.stat(dest).st_mode):raise ValueError("CSV file required")
            with open(dest, "r", encoding="utf-8-sig", newline="") as f:
                if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):raise ValueError("CSV file required")
                if os.fstat(f.fileno()).st_size>64*2**20:raise ValueError('CSV > 64 MiB')
                reader = csv.DictReader(f, delimiter=";")
                pid = 1
                for index,row in enumerate(reader):
                    if index>=250000:raise ValueError('CSV > 250000')
                    p = (row.get("path") or "").strip()
                    raw_avg = (row.get("avg_mb_s") or "").strip().replace(",", ".")
                    raw_gib = (row.get("cum_gib") or "0").strip().replace(",", ".")
                    if not p or not raw_avg:
                        continue
                    try:
                        avg_v = float(raw_avg)
                        gib_v = float(raw_gib)
                        if not (0 <= avg_v <= 1000000 and 0 <= gib_v <= 1e12):
                            continue
                    except ValueError:
                        continue
                    key = os.path.normcase(p)
                    base_map[key] = avg_v
                    base_pts.append({"id": pid, "cum_gib": gib_v, "avg": avg_v, "p5": None, "status": "ok", "path": p})
                    pid += 1
        except (OSError, ValueError, csv.Error) as e:
            return {"ok": False, "error": str(e)}

        if not base_pts:
            return {"ok": False, "error": _tr(self._lang, "Vybraný CSV neobsahuje žádné platné řádky s avg_mb_s.", "Selected CSV contains no valid rows with avg_mb_s.")}

        if len(base_pts) > MAX_GRAPH_POINTS:
            base_pts = decimate_points_preserve_dips(base_pts, MAX_GRAPH_POINTS // 2)

        with self._lock:
            cur_pts = [dict(p) for p in self._graph_points]

        deltas: List[float] = []
        sum_base = 0.0
        sum_cur = 0.0
        improved = 0
        regressed = 0
        for cp in cur_pts:
            c_avg = cp.get("avg")
            if type(c_avg) not in (float,int) or not math.isfinite(c_avg) or not 0<=c_avg<=1e6:
                continue
            b_avg = base_map.get(os.path.normcase(str(cp.get("path", ""))))
            if b_avg is None or b_avg <= 0:
                continue
            sum_base += b_avg
            sum_cur += float(c_avg)
            d = float(c_avg) - b_avg
            deltas.append(d)
            if d > 25.0:
                improved += 1
            elif d < -25.0:
                regressed += 1

        matched = len(deltas)
        mean_b = round(sum_base / matched, 0) if matched else None
        mean_c = round(sum_cur / matched, 0) if matched else None
        mean_d = round((sum_cur - sum_base) / matched, 0) if matched else None
        mean_pct = round(((sum_cur - sum_base) / sum_base) * 100.0, 1) if matched and sum_base > 0 else None

        return {
            "ok": True,
            "file_name": os.path.basename(dest),
            "total_base_rows": len(base_map),
            "points": base_pts,
            "matched": matched,
            "mean_base_avg": mean_b,
            "mean_cur_avg": mean_c,
            "mean_delta_mb": mean_d,
            "mean_delta_pct": mean_pct,
            "improved": improved,
            "regressed": regressed,
        }

    def get_history(self, limit: int = 400) -> Dict[str, Any]:
        total = 0
        if not os.path.exists(self._log_path):
            return {"ok": True, "rows": [], "total": 0, "exists": False}
        try:
            lim = max(1, min(5000, int(limit)))
        except (ValueError, TypeError):
            lim = 400
        tail: "deque[Dict[str, Any]]" = deque(maxlen=lim)
        def _reject_const(token):
            raise ValueError('Non-finite JSON constant: '+token)
        try:
            with open(self._log_path, "r", encoding="utf-8-sig", errors="replace") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        rec = json.loads(line, parse_constant=_reject_const)
                        if not isinstance(rec, dict):
                            continue
                        total += 1
                        tail.append(rec)
                    except (ValueError, TypeError):
                        continue
            rows = list(tail)
            rows.reverse()
            return {"ok": True, "rows": rows, "total": total, "exists": True}
        except OSError as e:
            return {"ok": False, "error": str(e), "rows": [], "total": 0, "exists": True}

    def delete_history(self,confirmed=False) -> Dict[str, Any]:
        with self._lock:
            if self._running or self._starting or self._closing or self._probing:
                return {"ok": False, "error": _tr(self._lang, "Během běžící operace nelze smazat historii.", "Cannot delete history while a job is running.")}
            if not os.path.exists(self._log_path):
                return {"ok": True, "message": _tr(self._lang, "Žádný .jsonl log neexistuje.", "No .jsonl log file exists.")}
            try:
                path=Path(self._log_path)
                if (confirmed is not True or path.name!='ssd_gentle_refresh_log.jsonl'
                        or path.parent.resolve()!=Path(self._data_dir).resolve()
                        or path.is_symlink() or path.resolve()!=path.absolute() or not path.is_file()):
                    return dict(ok=False,error=_tr(self._lang,'Potvrď přesun historie do zálohy.','Confirm archiving history.'))
                pending={}
                load_done_log(str(path),0,True,pending)
                if pending:return dict(ok=False,error=_tr(self._lang,'Nejdřív ověř soubor: ','Verify file first: ')+next(iter(pending))[0])
                backup=path.with_name(path.name+'.'+uuid.uuid4().hex+'.bak')
                path.rename(backup)
            except OSError as e:
                return {"ok": False, "error": str(e)}
        self._emit_log(_tr(self._lang, f"[LOG] Záloha historie: {backup}\n", f"[LOG] History backup: {backup}\n"), "warn")
        return {"ok": True, "message": _tr(self._lang, f"Historie přesunuta do {backup}", f"History moved to {backup}")}

    def export_csv(self) -> Dict[str, Any]:
        with self._csv_lock:
            has_stream = os.path.exists(self._tmp_csv_path) and self._csv_row_count > 0
        if not has_stream:
            return {"ok": False, "error": _tr(self._lang, "Zatím nejsou k dispozici žádná naměřená data.", "No measurement data available yet.")}
        if self._window is None:
            return {"ok": False, "error": _tr(self._lang, "Okno není připraveno.", "Window is not ready.")}
        try:
            import webview
            dlg_type = getattr(webview, "FileDialog", None)
            save_const = dlg_type.SAVE if dlg_type is not None else webview.SAVE_DIALOG
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            res = self._window.create_file_dialog(
                save_const,
                save_filename=f"ssd_mereni_{ts}.csv",
                file_types=(_tr(self._lang, "CSV tabulka (*.csv)", "CSV spreadsheet (*.csv)"), _tr(self._lang, "Všechny soubory (*.*)", "All files (*.*)")),
            )
            if not res:
                return {"ok": False, "cancelled": True}
            dest = res if isinstance(res, str) else res[0]
            if not dest.lower().endswith(".csv"):
                dest += ".csv"
            with self._csv_lock:
                if self._active_csv_file is not None:
                    try:
                        self._active_csv_file.flush()
                    except OSError:
                        pass
                shutil.copyfile(self._tmp_csv_path, dest)
            return {"ok": True, "path": dest}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def save_png_data(self, data_url: str) -> Dict[str, Any]:
        if not isinstance(data_url, str) or len(data_url) > 50 * 1024 * 1024 or not data_url.startswith("data:image/png;base64,"):
            return {"ok": False, "error": _tr(self._lang, "Neplatná data obrázku.", "Invalid image data.")}
        try:
            png_bytes = base64.b64decode(data_url.split(",", 1)[1], validate=True)
        except Exception:
            return {"ok": False, "error": _tr(self._lang, "Neplatná data obrázku.", "Invalid image data.")}
        if len(png_bytes) < 8 or png_bytes[:8] != b"\x89PNG\r\n\x1a\n":
            return {"ok": False, "error": _tr(self._lang, "Neplatná data obrázku.", "Invalid image data.")}
        if self._window is None:
            return {"ok": False, "error": _tr(self._lang, "Okno není připraveno.", "Window is not ready.")}
        try:
            import webview
            dlg_type = getattr(webview, "FileDialog", None)
            save_const = dlg_type.SAVE if dlg_type is not None else webview.SAVE_DIALOG
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            res = self._window.create_file_dialog(
                save_const,
                save_filename=f"ssd_graf_{ts}.png",
                file_types=(_tr(self._lang, "PNG obrázek (*.png)", "PNG image (*.png)"),),
            )
            if not res:
                return {"ok": False, "cancelled": True}
            dest = res if isinstance(res, str) else res[0]
            if not dest.lower().endswith(".png"):
                dest += ".png"
            with open(dest, "wb") as f:
                f.write(png_bytes)
            return {"ok": True, "path": dest}
        except Exception as e:
            return {"ok": False, "error": str(e)}
