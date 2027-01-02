import time
from typing import List
from app.core.paths import check_pause_and_stop
from app.core.safety import guard_sample
from app.core.telemetry import query_drive_telemetry
from app.core.windows import (
    COOLDOWN_BYTES, COOLDOWN_SECONDS, MoveSafetyStop, THERMAL_CHECK_INTERVAL_S,
    THERMAL_POLL_SLEEP_S, _tr,
)
from app.methods.v4_system import v4_alarm, v4_maintenance, v4_peak


class WorkerThermal:
    def check_sample(self, sample):
        required = bool(self.session and (self.session.strict or self.session.opt.get('smart_guard')))
        guard_sample(sample, self.lang, writing=self.apply_mode, required=required,
                     confirmed=self.cfg.get('wearConfirmed'),
                     on_unsafe=lambda value: v4_alarm(self.session, value, 'SMART / temperature'))

    def check_thermal_guard(self, cur_file: str, force_now: bool = False, sample=None) -> None:
        if not self.target_drive_letter or (not self.apply_mode and not self.thermal_guard
                and not (self.session and (self.session.strict or self.session.opt.get('smart_guard')))):
            return
        now_th = time.perf_counter()
        if self.apply_mode and (self.cfg.get('full4') or (self.session and self.session.opt['safe'] and not self.cfg.get('data_only4'))) and now_th>=self.next_maintenance_check:
            if v4_maintenance():
                raise MoveSafetyStop(_tr(self.lang,'Nelze vyloučit údržbu Windows.','Possible Windows maintenance.'))
            self.next_maintenance_check=now_th+10
        if not force_now and self.last_thermal_check_t and (now_th - self.last_thermal_check_t) < THERMAL_CHECK_INTERVAL_S:
            return
        self.last_thermal_check_t = now_th
        tel = sample if sample is not None else query_drive_telemetry(self.target_drive_letter + "\\")
        temp_c = tel.get("temp_c")
        self.stats["current_c"]=temp_c
        if temp_c:self.stats["peak_c"]=max(self.stats.get("peak_c") or 0,temp_c)
        v4_peak(self.session,tel)
        self.check_sample(tel)
        if not self.thermal_guard:return
        if temp_c is None or temp_c < self.thermal_max_c:
            return
        cool_start = time.perf_counter()
        self.emit(
            _tr(
                self.lang,
                f"[TEPELNÁ POJISTKA] Disk {self.target_drive_letter}\\ dosáhl {temp_c} °C "
                f"(limit {self.thermal_max_c} °C) — čekám na vychladnutí na ≤ {self.thermal_resume_c} °C...\n",
                f"[THERMAL GUARD] Drive {self.target_drive_letter}\\ reached {temp_c} °C "
                f"(limit {self.thermal_max_c} °C) — waiting to cool to ≤ {self.thermal_resume_c} °C...\n",
            ),
            "warn",
        )
        with self.api._lock:
            cool_prev_paused = self.api._paused_accum_s
            self.api._progress["cur_file_pct"] = None
            self.api._progress["cur_phase"] = _tr(self.lang, "Chlazení", "Cooling")
        self.set_status(_tr(self.lang, f"Chlazení SSD ({temp_c} °C → ≤ {self.thermal_resume_c} °C)...", f"Cooling SSD ({temp_c} °C → ≤ {self.thermal_resume_c} °C)..."), cur_file, self.stats)
        cool_deadline = time.perf_counter() + 900.0
        none_streak = 0
        try:
            while True:
                for _ in range(int(THERMAL_POLL_SLEEP_S * 5)):
                    check_pause_and_stop(self.api._stop_event, self.api._pause_event)
                    time.sleep(0.2)
                tel2 = query_drive_telemetry(self.target_drive_letter + "\\")
                v4_peak(self.session,tel2)
                t2 = tel2.get("temp_c")
                self.stats["current_c"]=t2
                self.check_sample(tel2)
                if t2 is None:
                    none_streak += 1
                    if none_streak < 3:
                        continue
                    raise MoveSafetyStop(_tr(self.lang,"Při chlazení zmizel údaj o teplotě.","Temperature unavailable during cooling."))
                none_streak = 0
                if t2 <= self.thermal_resume_c:
                    self.emit(
                        _tr(
                            self.lang,
                            f"[TEPELNÁ POJISTKA] SSD vychladlo na {t2} °C — pokračuji.\n",
                            f"[THERMAL GUARD] SSD cooled to {t2} °C — resuming.\n",
                        ),
                        "ok",
                    )
                    self.last_thermal_check_t = time.perf_counter()
                    return
                if time.perf_counter() >= cool_deadline:
                    raise MoveSafetyStop(_tr(self.lang,"SSD nevychladlo do 15 minut.","SSD did not cool within 15 minutes."))
                self.set_status(_tr(self.lang, f"Chlazení SSD ({t2} °C → ≤ {self.thermal_resume_c} °C)...", f"Cooling SSD ({t2} °C → ≤ {self.thermal_resume_c} °C)..."), cur_file, self.stats)
        finally:
            with self.api._lock:
                user_paused_during = max(0.0, self.api._paused_accum_s - cool_prev_paused)
                self.api._paused_accum_s += max(0.0, (time.perf_counter() - cool_start) - user_paused_during)

    def run_slc_pause_and_thermal(self, cur_p: str) -> None:
        while self.bytes_since_cooldown >= COOLDOWN_BYTES:
            self.emit(
                _tr(
                    self.lang,
                    f"[PAUZA SLC] Zapsáno/přesunuto {self.bytes_since_cooldown / (1024**3):.1f} GiB "
                    f"- {COOLDOWN_SECONDS}s pauza pro SLC cache a chlazení...\n",
                    f"[SLC PAUSE] Written/moved {self.bytes_since_cooldown / (1024**3):.1f} GiB "
                    f"- {COOLDOWN_SECONDS}s pause for SLC cache and cooling...\n",
                ),
                "warn",
            )
            slc_start = time.perf_counter()
            with self.api._lock:
                slc_prev_paused = self.api._paused_accum_s
                self.api._progress["cur_file_pct"] = None
                self.api._progress["cur_phase"] = _tr(self.lang, "SLC pauza", "SLC pause")
            slc_lbl = _tr(self.lang, f"SLC / teplotní pauza ({COOLDOWN_SECONDS} s)...", f"SLC / thermal pause ({COOLDOWN_SECONDS} s)...") if self.thermal_guard else _tr(self.lang, f"SLC pauza ({COOLDOWN_SECONDS} s)...", f"SLC pause ({COOLDOWN_SECONDS} s)...")
            self.set_status(slc_lbl, cur_p, self.stats)
            try:
                for _ in range(COOLDOWN_SECONDS * 10):
                    check_pause_and_stop(self.api._stop_event, self.api._pause_event)
                    time.sleep(0.1)
            finally:
                with self.api._lock:
                    up_slc = max(0.0, self.api._paused_accum_s - slc_prev_paused)
                    self.api._paused_accum_s += max(0.0, (time.perf_counter() - slc_start) - up_slc)
            self.check_thermal_guard(cur_p, force_now=True)
            self.bytes_since_cooldown -= COOLDOWN_BYTES

    def make_write_chunk_cb(self, cur_p: str, acc_ref: List[int]):
        def _on_chunk(delta_b: int) -> None:
            acc_ref[0] += delta_b
            self.bytes_since_cooldown += delta_b
            if self.bytes_since_cooldown >= COOLDOWN_BYTES:
                self.run_slc_pause_and_thermal(cur_p)
            else:
                self.check_thermal_guard(cur_p)
        return _on_chunk
