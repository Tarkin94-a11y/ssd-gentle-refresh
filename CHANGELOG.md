# Changelog

All notable changes to **SSD Gentle Refresh**. For the full historical technical specification, see [`docs/TECHNICAL_SPEC_EN.txt`](docs/TECHNICAL_SPEC_EN.txt) or [`docs/TECHNICAL_SPEC_CS.txt`](docs/TECHNICAL_SPEC_CS.txt).

## v10.0 WebView · Account-free updates

In Pro mode open **SSD Lab → Updates → Check version**. The app reads the latest public stable release and release notes from GitHub over HTTPS. No GitHub CLI, account or token is required. To upgrade from 9.19.11 or earlier, download the 10.0 executable manually from [Releases](../../releases).

- **Check at startup** is off by default. The switch on the Updates tab saves immediately. When enabled the app checks metadata at launch. Executables are downloaded only on request.
- **Not now** dismisses the notice. **Skip version** suppresses automatic notifications for that version. Manual checks still show it.
- **Download and verify** checks release immutability, file name, URL, size and SHA-256 against GitHub API metadata. It saves the new EXE beside the original. Close the old version before starting the new one. The app never launches or overwrites executables automatically.
- Downloads are disabled during jobs and in diagnostics-only mode. Anonymous checks cannot see private releases even if your browser is signed in. If authorized, download the EXE from Releases manually in that case.

Version 10.0 passed 277 program tests including 17 updater tests and 310 WebView2 checks. We tested the private repository response and replayed the download locally with GitHub metadata and the actual 9.19.11 EXE. The full public download path for this repository remains untested. The NTFS VHDX relocation results refer to version 9.19.11.

## v9.19.11 WebView

- **SMART** – V4 stops and explains when required health or temperature readings are unavailable. Missing readings alone no longer create a persistent V1–V3 hold. This also covers 9.19.10 records containing only missing readings without evidence of a fault. Actual SMART alarms and serious media errors still block Refresh on the affected volume. Back up data and investigate the disk first. A successful V4 Scan with satisfactory telemetry clears the hold.
- **Locked files** – after the final sharing violation the file is counted once as locked. Close the application using it and retry the remaining queue. Repeat Scan if the file identity changed.
- **Fragmentation** – when contiguous moves are preferred, NTFS Move looks for space for an entire extent in the current bitmap window while retaining the configured transfer chunk size. If space is insufficient or taken by another process, smaller runs remain available. The log warns if fragment count increases. Results depend on available space.

### V1–V4 audit results

| Windows test suite | Passed |
| --- | ---: |
| Program tests across V1–V4 | 260/260 |
| Czech and English WebView2 interface checks | 303/303 |
| Integration scenarios on an isolated NTFS VHDX | 12/12 |

- **File integrity.** V1 and V2 replacements preserved SHA-256, file size, modification time and permissions. NTFS moves also preserved file IDs. Both hard links remained usable after V2 moved their shared data once.
- **Fragmentation.** Across six verified whole-file moves, the fragment count fell from three to two in two cases and stayed unchanged in four. These results depend on the layout of free space.
- **Recovery and write limits.** A selective move relocated only the requested 512 of 2,048 clusters. An interrupted 8 MiB move resumed after 1 MiB and completed the remaining 7 MiB. A separate over-budget request left the file and its cluster map unchanged.
- **Queue handling.** A locked file counted once and moved after the writer closed. After reloading the queue, V4 skipped a replacement file with a different ID even though its size and modification time matched the original.
- **Release verification.** The main Python code embedded in the [v9.19.11 executable](https://github.com/Tarkin94-a11y/ssd-gentle-refresh/releases/tag/v9.19.11) matched the compiled test source. GitHub CLI verified the executable against the immutable release.

**Test limits.** The backend performed real NTFS moves. V4 stopped when required telemetry was unavailable, without creating a persistent hold. Successful V4 moves used simulated SMART and temperature readings. The audit did not establish safety on a live Windows system volume, recovery across an actual reboot or a physical NAND refresh benefit.

## v9.19.10 WebView (local build, included in 9.19.11)

- Select **V4 System Safe** in the method list and run a fresh **Scan** after upgrading. Old V4 queues are rejected. Run as administrator for Refresh. Check the volume, disk number, Scan age, temperature, selected files and upper estimate against the write limit before confirming. Selective moves may write less.
- Below 24 hours the standard workflow applies. Between 24 and 72 hours the input SHA pass also checks speed and removes fast files from the queue. Partial operations use resume checks. Selective ranges are confirmed individually. Repeat Scan after 72 hours or if the timestamp is invalid.
- Before a system volume refresh the app checks for processes associated with updates, installers and driver servicing. If detected or unavailable, defer, check again or choose **Data only**. Only single-link files under Users outside AppData are eligible in that mode. Remaining candidates stay queued. Process detection is a heuristic and maintenance can start later.
- V4 requires local NTFS with a drive letter, volume GUID and one physical disk. It enforces Move, SHA-256, cluster checks, exclusions and a 70 °C limit. Auto-TRIM stays off even when enabled in SSD Lab. Temporary sharing violations are retried once before relocation. Unavailable queued files can be processed later.
- A V4 SMART alert, missing telemetry or serious media error records a hold on V1–V4 Refresh for that volume in the local database. Back up data and investigate disk health first. A successful fresh V4 Scan with satisfactory telemetry clears the hold. Scope is the volume GUID and this database. Manual TRIM remains separate.
- Enable **Verify after reboot** independently in SSD Lab for future SHA-verified files. Open the app after restarting and leave it running. The scheduler checks estimated boot time every minute with a two-minute tolerance. It measures read speed, validates SHA and records results in the database. Manual verification may process future checks early.
- V4 and HTML reports include SHA-verified file and byte counts, matched clusters, mapping failures, peak sampled temperature, changes in health and media errors, and incomplete verification. A dash indicates missing data. Results describe logical NTFS moves.

## v9.19.9 WebView

V3 uses NTFS Move only. V2, V3 and V4 share file and volume identity checks, file locking and per-request write budget enforcement. Enabling SHA requires a complete read before relocation. Confirmed hash mismatches and serious read errors stop further writes and Auto-TRIM.

Retry locked files, Prefer contiguous moves and Verify cluster relocation default to on in V3. Temporary sharing violations are retried once. Pending SHA checks can be completed in SSD Lab without rewriting data. Verification checks NTFS locations only. It cannot determine NAND placement. Preferring contiguous runs does not guarantee fewer fragments.

Rescan legacy queues without file identities. Interrupted moves record completed logical ranges. On a subsequent V3 run the application checks identity, SHA, ranges and the current NTFS mapping before resuming. If the checkpoint is unverifiable, rescan and inspect the file. Ignore history with a newly scanned queue allows restarting the operation from scratch, potentially increasing writes. Pending SHA verification still takes priority.

## v9.19.8 WebView

V2 keeps V1 Replace for regular data and NTFS Move for system paths and hard links. If Move is unavailable only ordinary data is processed. Existing queue entries requiring Move are retained. Run as administrator on local NTFS for Move.

“Retry locked files” defaults to on in V2. Temporary sharing conflicts get one more attempt at the end of Refresh. After a successful move only reading and SHA-256 are retried. Use “Finish verification” in the SSD Lab recovery list to check pending files without rewriting them. Run Scan again if file identity changes.

V2 checks file identity, timestamp, size, actual extents and remaining write budget before issuing moves. With SHA enabled a complete input hash is required. CRC errors, serious I/O errors or confirmed hash mismatches stop the run and prevent Auto-TRIM. Check disk health and backups before another run. Results and HTML reports distinguish methods and pending checks. Fallback and second-pass counts overlap other rows. The budget tracks logical operations requested by the program.

## v9.19.7 WebView

- V1 restores timestamps and attributes under the verification lock and checks creation time, modification time and managed attributes before deleting the backup. On failure it reports a conflict and keeps available copies. History uses the verified modification time. ReplaceFileW no longer ignores permission merge errors. This also applies to the replace step in hybrid mode.

## v9.19.6 WebView

- **Scan recommendations** let you select recommended files, select all slow files or dismiss the review. Refresh requires confirmation. Recommendations require a retest and AVG below 60% or P5 below 36% of the AVG threshold. Busy samples are excluded.
- **NTFS heatmap** supports 512, 2,048 and 8,192 regions with wheel zoom. Explore minimum speed, maximum block read time, age since file modification, slow block fraction, refreshed files, read errors and file AVG change. Locations reflect the original scan. Legacy scans retain the 512-region speed map.
- **Refresh results** compare matched AVG and P5 readings, slow block counts, bytes in faster, stable (±5%) and slower files, writes and temperature. Replace uses temporary copy read-back for the second measurement. Optional 24-hour, 7-day and reboot checks appear alongside the originating refresh in History.
- **SSD Lab → Settings** offers two optional write guards. Skip a file after two gains below 10% for the same volume, path, size and modification time. Stop a run when the median gain of the last ten verified refreshes falls below 10%.
- **SSD Lab → Updates** checks releases on request. Install a current GitHub CLI under Program Files\GitHub CLI or LocalAppData\Programs\GitHub CLI and sign in with access to this repository. The app runs gh release verify-asset before saving a new executable beside the original. Close the app and launch the new version. Launch the original to roll back. Both use the same local data folder. Operation is offline by default.

Includes editable v1–v3 presets, locked v4 safeguards, reset, seven exclusion groups and simplified EZ. EZ checks the Windows volume and selects v4 for the system, v1 for data or the applicable data queue method.

## v9.19.2 WebView (2026-12-21)

UX cleanup release on top of `v9.19.1 WebView`:

- **Intuitive `v1–v4` Refresh Method numbering** (ordered from simplest/safest data method to strictest OS protection):
  | Value | Czech label | English label |
  | --- | --- | --- |
  | `replace` | **`v1 Bezpečný přepis (kopie + SHA-256 — hry/data)`** | **`v1 Safe Replace (.tmp copy + SHA-256 — games/data)`** |
  | `hybrid` | **`v2 Systémový hybrid (Windows/WinSxS + v1 pro data)`** | **`v2 System Hybrid (Windows/WinSxS + v1 for data)`** |
  | `move` | **`v3 Čistý NTFS Move (FSCTL_MOVE_FILE pro vše)`** | **`v3 Pure NTFS Move (FSCTL_MOVE_FILE for all)`** |
  | `safe` | **`v4 System Safe (pro C:\ — jen Move + přísné ochrany)`** | **`v4 System Safe (for C:\ — Move only + strict guards)`** |
- **Moved `System Safe` out of `SSD Lab → Settings` into the Method dropdown (`v4 System Safe`):**
  - Removed the duplicate `System Safe` checkbox from `SSD Lab → Settings` (8 switches remain).
  - Selecting `v4 System Safe` immediately displays `SSD Lab · v4 Safe` in the header, preserves `method: "safe"` in `last_config` (`config.json`) and `labPolicy()`, activates `opts["safe"] = True` with strict `NTFS Move` + mandatory `SHA-256` + `Anti-jitter` + thermal/SMART guards + `X_SYSTEM` exclusions on the backend, and normalizes `qWarnMethod` against `safe` queues.
  - Legacy `sgr20.options.json` with `safe: true` automatically migrates to `v4 System Safe` on startup; choosing `v1`/`v2`/`v3` cleanly overrides legacy `safe: true`.

![v1–v4 Method Dropdown with v4 System Safe](assets/screenshot_methods_v1_v4.png)

*Verified: static audit `dup_top={} api=38/38 missing=[] i18n=302/302 diff=[] synwarn=0`, backend `v1–v4` & `v4 System Safe` checks passed, `10/10` headless Edge CDP checks (`0` JS exceptions), local EXE `0` bytecode diffs (without `--uac-admin`).*

## v9.19.1 WebView (2026-12-21)

UX hardening patch release on top of `v9.19 WebView`:

- **Diagnostics-only visual & functional lock (`SSD Lab → Settings → Diagnostics only`):**
  - Enabling and saving **`Diagnostics only`** now immediately highlights `SSD Lab · Read only` / `SSD Lab · Jen čtení` in amber, switches back to **`Scan`**, and visibly **disables and greys out** **`Refresh (write)` / `Refresh (obnova)`**, **`TRIM (defrag /L)`**, **`Auto-TRIM`**, and **`+ TMP` / `+ BAK`** inside `SSD Lab → Recovery` with localized tooltips explaining why.
  - Blocks programmatic `setMode(true)` and `xrecover(..., "tmp"|"bak")`, and preserves the lock when `setControlsDisabled(false)` re-enables controls after a `Scan` finishes.
- **Clearer button & UI terminology (`DRY-RUN` → `Scan`, `APPLY` → `Refresh`):**
  - Updated 91 UI-facing strings across HTML, `I18N.cs`, `I18N.en`, Help, tooltips, confirmation modals, toasts, and `SSD Lab` (`Scan (read)` / `Refresh (write)`, `▶ Start Scan`, `▶ Refresh from Scan`, `▶ Start Refresh`, `Periodic Scan`, `Scan → Refresh`, etc.).
  - Internal machine keys (`apply`, `use_dry_queue`, `mode: "dry-run"`, `ssd_gentle_refresh_queue.json`, `sgr20.sqlite`, `sgr20.options.json`) remain untouched for backward compatibility.

![Diagnostics-only Mode Lock & Scan/Refresh Labels](assets/screenshot_diag_lock.png)

*Verified: `9/9` headless Edge CDP checks (`0` JS exceptions), static audit `dup_top={} api=38/38 missing=[] i18n=301/301 diff=[] synwarn=0`, local EXE `0` bytecode diffs (without `--uac-admin`).*

## v9.19 WebView (2026-12-21)

Major feature release integrating **SSD Lab** (diagnostics, SQLite history, safety profiles, crash recovery, scheduling, experimental selective cluster refresh), moving the **512-region NTFS Heatmap** into a dedicated main tab right next to *Measurement Graph*, and folding in the **post-replace destination verification** and **backup-directory exclusion** hardening from the v9.18 audit.

> **Important notes:**
> - Internal local data files remain `sgr20.sqlite` and `sgr20.options.json` for seamless compatibility with local pre-release builds.
> - *Selective Block Refresh* is marked **experimental**.
> - Observed `ReadFile` throughput cannot by itself prove physical NAND cell drift or physical NAND placement. Always back up important data before running `APPLY`.

### 1. Smarter Degradation Detection

#### Adaptive Speed Threshold *(off by default)*
Instead of relying solely on one fixed threshold across all file sizes, SSD Gentle Refresh can auto-calibrate per file-size class from the current run on the same volume (up to 200 samples per class). After 5 valid measurements, the class threshold becomes **50 % of the 75th percentile** (`floor(0.75 × (n − 1))`); `P5` remains `0.6 × AVG`.

| File size class | Illustrative reference speed | Example threshold (50 % of P75) |
| --- | :---: | :---: |
| `< 16 MiB` | `1,800 MB/s` | `900 MB/s` |
| `16 – < 64 MiB` | `3,200 MB/s` | `1,600 MB/s` |
| `64 – < 256 MiB` | `4,800 MB/s` | `2,400 MB/s` |
| `256 – < 1,024 MiB` | `5,500 MB/s` | `2,750 MB/s` |
| `≥ 1,024 MiB` | `6,000 MB/s` | `3,000 MB/s` |

*Values above are illustrative; the app computes live thresholds from your own SSD measurements.*

#### Slowdown Score (`0–100`)
Each measured file receives a composite score (`0–100`) weighting **AVG drop** (`30`), **P5 drop** (`20`), **worst block** (`10`), **slow-block fraction** (`15`), and **regression vs previous run** (`15`), plus `+10` for repeated dips, `−10` under heavy disk load, and `−5` when starting at `≥ 60 °C`.

| Score | Interpretation |
| --- | --- |
| `0–19` | No significant slowdown |
| `20–39` | Mild slowdown |
| `40–59` | Re-measurement recommended |
| `60–79` | Refresh candidate |
| `80–100` | Severe confirmed slowdown |

### 2. Selective Block Refresh *(experimental)*
For huge files (e.g. a `100 GiB` VM disk or game archive) where only a few zones read slowly, **Selective Block Refresh** merges repeatedly slow confirmed block ranges and moves only the affected NTFS clusters via `FSCTL_MOVE_FILE` — while still verifying file identity and full-file `SHA-256` before moving.

```text
100 GiB file (conceptual logical clusters)
[G][G][G][G][G][R][G][G][G][G]
[G][G][G][G][G][G][G][R][G][G]   G = fast regions
[G][G][G][G][G][G][G][G][G][G]   R = repeatedly slow regions
[G][G][R][G][G][G][G][G][G][G]
```

| Parameter | Full-file method | Selective method |
| --- | :---: | :---: |
| File size | `100 GiB` | `100 GiB` |
| Slow regions | `7.5 GiB` | `7.5 GiB` |
| Logically moved data | `100 GiB` | `7.5 GiB` |
| Theoretical move reduction | — | `92.5 %` |

*Note: Requires a completed `DRY-RUN` with identical mode and block size. Unconfirmed ranges skip the file; never silently falls back to full-file rewrite.*

### 3. Dedicated NTFS Heatmap Tab (moved next to Measurement Graph)
The **512-region NTFS logical cluster heatmap** (`Mapa a soubory`) has been moved out of the `SSD Lab` dialog into a first-class tab right next to **Measurement Graph** (`Graf měření | Heatmapa | Fronta | Výstup operací | Historie (.jsonl) | ? Nápověda`).

- **Legend:** red (`< 60 %` of threshold), amber (`< threshold`), green (`≥ threshold`), grey (no data / unmeasured).
- Click any region to filter files, search by path (with `Enter` key support), click a file path to inspect historical trend, and export standalone **HTML reports**.
- Auto-refreshes on live `CS | EN` language switches and after runs complete.

![NTFS Heatmap Tab](assets/screenshot_heatmap.png)

### 4. SQLite Performance History Database (`sgr20.sqlite`)
Complements CSV and JSONL logs with per-SSD and per-file history (`runs` up to 100, `files` up to 300 per view, `trend` up to 100 measurements per path/volume). Enables long-term slowdown tracking, repeat-refresh cooldown interval (days), zero-gain detection (`⚠`), and cross-SSD comparisons.

### 5. Delayed Verification (`24 h`, `7 days`, optional post-reboot)
Verifies whether a refresh actually held up after controller SLC/DRAM cache cooled down. Checks volume identity, size, `mtime`, `SHA-256`, and read speed after `24 hours`, `7 days`, and optionally after a reboot (detected when OS boot time shifts by > 2 min). Periodic `DRY-RUN` schedules run only while the app is open and never trigger `APPLY`.

![SSD Lab Schedule & Delayed Verification](assets/screenshot_ssdlab_schedule.png)

### 6. System Safe Profile & Custom Exclusions
Hardened preset for live OS drives (`C:\`) plus user-editable exclusions (`*.vhdx`, `*.pst`, folder paths, masks):

| Setting | System Safe value |
| --- | --- |
| Method | `NTFS Move` only (auto-fallback to `Replace` blocked) |
| `SHA-256` & `Anti-jitter` | Mandatory |
| Missing SHA / modified file / SMART failure | Skip / block protected write |
| `Full Refresh` | Off |
| `DRY-RUN` before `APPLY` | Mandatory (same mode & block size) |
| Thermal guard & `OneDrive` skip | Mandatory |
| `Auto-TRIM` | Separate opt-in toggle (off by default) |

![SSD Lab Settings](assets/screenshot_ssdlab_settings.png)

### 7. Disk Load Guard
Monitors available `PhysicalDisk` performance counters (queue length `≥ 3`, or active time `≥ 90 %` combined with latency `≥ 15 ms` or writes `> 10 MB/s`). Waits up to `10 s` before skipping to reduce false-positive slow readings from background activity (e.g. Defender scans).

### 8. Extended SMART Diagnostics (Before / After / Delta)
Displays `SMART` metrics before and after runs alongside the delta, compares **program-written bytes (`GiB`)** against **device `Host Writes` delta (`GiB`)**, reports **BitLocker status** (`manage-bde -status`), and compares runs and SSDs side-by-side.

![SSD Lab History & SMART](assets/screenshot_ssdlab_history.png)

### 9. Transactional Journal & Crash Recovery
Tracks operation phases in SQLite (`DISCOVERED → SCANNED → ... → FINAL_VERIFIED → COMPLETED`). After an interruption, **`SSD Lab → Recovery`** lets you inspect original/TMP/BAK paths, compare `SHA-256`, jump to `DRY-RUN`, or manually restore separate `.recovered-<id>` copies without ever deleting backups automatically.

![SSD Lab Crash Recovery](assets/screenshot_ssdlab_recovery.png)

### 10. Additional Practical Improvements
- **Custom exclusions** (folders, extensions, wildcard masks)
- **Rate limit (`MB/s`)** between blocks (`0` disables)
- **Low / background I/O priority** for worker threads
- **Pause on battery** (resumes on AC power)
- **Scheduled `DRY-RUN`** (never auto-applies)
- **Standalone HTML report export**
- **Pre-`APPLY` write & time estimate** (from `DRY-RUN` queue)
- **Multi-SSD run comparison**
- **Diagnostics-only mode** (blocks `APPLY`, recovery restore writes, and `TRIM`)
- **BitLocker volume status**
- **Zero-gain refresh detection (`⚠`)**

### Stability & Audit Hardening Included in v9.19
- Post-replace verification of the **destination file** (closes `test_changed_temp` and `test_retry_changed_temp`).
- `keep_tmp_on_error` set immediately upon `1176`/`1177` before path checks (closes `test_recovery_before_check`).
- Incomplete-scan tracking for child `is_dir` / `os.lstat` failures (closes `test_partial_scan_child_stat`).
- Short-write byte accounting before raising `IOError` (closes `test_short_write`).
- `_inside_refresh_backup()` excludes `.ssdrefresh.bak.<pid>.<hex8>` directories from scanning and queueing (closes `test_backup_not_scan_target`).

### Verification Summary
- **Static audit:** `dup_top={}`, `api=38/38`, `missing=[]`, `i18n=301/301`, `diff=[]`, `synwarn=0`.
- **Backend suite:** `57/57 passed` (live read-only `C:\`, `D:\`, `G:\` + isolated NTFS/exFAT `replace E2E` + cross-process `Global\` mutex).
- **Heatmap & SSD Lab Edge CDP suite:** `13/13 passed`, `0 JS runtime exceptions`.
- **Astra v9.18 `WindowsIO` regression checks:** all real `WindowsIO` tests pass — including all 6 previously failing `v9.18` scenarios (`test_changed_temp`, `test_retry_changed_temp`, `test_recovery_before_check`, `test_short_write`, `test_backup_not_scan_target`, `test_real_readonly`). *(6 mock-based `Audit` tests from `test_v918.py` differ due to the extra destination-handle read in `test_collision_retry` and mock `os` objects passed into `_inside_refresh_backup`.)*
- **Local EXE:** `SSDGentleRefresh_v9.19.exe` (`13,917,359 B`, SHA-256 `3698BDE851B8FD76DA40DA06B09DD81D1247C4FACC860C9D1CED2752F93AC47E`, **0 bytecode diffs**, built without `--uac-admin`).

## v9.18 WebView (2026-12-20)
Closes all **6 findings** from the extended GPT 6.3 Astra verification of v9.17 (**60/60 updated + new regression tests pass**, including `FILE_SHARE_READ` write-blocking proof, pre-existing backup-dir collision, `SourceModifiedError` TBW accounting, and real read-only file replace). In-app audit subtitle updated to **"Audited as of v9.18"** / **"Auditováno k verzi v9.18"**.
- **#1 (`1176`/`1177` recovery collision keeps verified `.tmp`):** Added `keep_tmp_on_error` set at entry to recovery (and on missing-original failure after retries); generic `except BaseException:` cleanup never removes the verified copy once recovery is entered.
- **#2 (single TBW accounting across all Replace outcomes):** Moved `written_out` / `file_size` accounting into one nested `try ... finally:` around `refresh_single_file_replace()` so `ReplaceConflictError` and `SourceModifiedError` (as well as `OSError`/`RuntimeError`/`StopRequested`/success) consume budget accurately without inflating `refreshed_files` or running past `max_write_gb`.
- **#3 (exclusive per-operation backup directory):** Created a fresh `.ssdrefresh.bak.<pid>.<hex8>` directory via `os.mkdir` (retrying up to 8× on `FileExistsError`) and placed `backup.ssdrefresh.bak` inside it; removed only with `os.rmdir` when empty, so prior backups can never be overwritten or deleted.
- **#4 (eliminate close-then-delete window on verified backup):** Opened `win_bak` once with `GENERIC_READ | DELETE` and `FILE_SHARE_READ`, verified attributes/link count/size/`mtime_ns` via `GetFileInformationByHandle` plus primary-stream SHA-256, and deleted that **exact same open handle** via `SetFileInformationByHandle(FileDispositionInfo)` before `CloseHandle` — never calling `os.remove(win_bak)`. If handle-based deletion fails, the verified backup is kept with a warning.
- **#5 (partial scan with new hits preserves queue):** Gated `DRY-RUN` queue saving and clearing (and matching summary output) on `not root_blocked_onedrive and not unreadable_dirs and (scan_completed_ok or stopped_by_user)`.
- **#6 (`TRIM` & Auto-TRIM thread-start failure cleanup):** Handled `threading.Thread` creation/start failures in both `_run_trim_inner` and `_worker_run` Auto-TRIM handoff (plus `_worker_thread = None` / `set_prevent_sleep(False)` in `_start_job_inner`), restoring idle state, releasing the disk mutex, clearing sleep prevention, and reporting the error cleanly.

## v9.17 WebView (2026-12-20)
Closes all **5 findings** from the extended GPT 6.3 Astra verification of v9.16 (all 10 real `WindowsIO` tests pass; 44/45 on the unmodified v9.16 test script where the sole mock difference `test_collision_retry` reflects the new 5th `CreateFileW` call verifying backup SHA-256). In-app audit subtitle updated to **"Audited as of v9.17"** / **"Auditováno k verzi v9.17"**.
- **#1 (same-size, same-mtime late edit):** Before deleting `.ssdrefresh.bak` after `ReplaceFileW`, verify its primary-stream **SHA-256** against `src_digest` under a `FILE_SHARE_READ` handle (no concurrent writer allowed while hashing). Mismatch or read failure keeps `.ssdrefresh.bak` on disk and raises dedicated `ReplaceConflictError` (logged as CSV `conflict_post_replace`, `errors += 1`, NOT `skipped_modified`).
- **#2 (reappearing target during `1176`/`1177` recovery):** Switched recovery from `os.replace` to `os.rename` (`MoveFileW`), which fails atomically with `FileExistsError` instead of overwriting a newly created file; stops retrying immediately and keeps both paths untouched.
- **#3 (`unknown` / `missing` backup state):** Explicitly handle `_win32_path_state(win_bak) != "exists"` by raising `ReplaceConflictError` naming `win_bak` (never reports silent success).
- **#4 (close race at thread publication):** Perform final `_closing` check, `_stop_event.clear()`, `_worker_thread = t`, and `t.start()` under one `self._lock` in both `_start_job_inner` and `_run_trim_inner` (releasing mutex cleanly outside the lock if closing). `_shutdown_graceful()` now also waits on `self._starting` before finalizing or returning `True`.
- **#5 (unreadable child folders):** `iter_eligible_files()` records unreadable subfolders in `unreadable_dirs`; `_worker_run` logs them and leaves the prior saved `DRY-RUN` queue untouched when a scan is incomplete.
- Updated technical specs section 2.3 A (unique `.tmp` name, `CREATE_NEW`, no foreign `.tmp` attribute changes, no `WRITE_THROUGH`, `lpBackupFileName` SHA-256 check, `os.rename` recovery).

## v9.16 WebView (2026-12-20)
Closes all **7 remaining / new items** from the extended GPT 6.3 Astra verification of v9.15 (**35/35 regression tests now pass**). In-app audit subtitle updated to **"Audited as of v9.16"** / **"Auditováno k verzi v9.16"**.
- **#01 (last-window concurrent edit):** Pass unique `lpBackupFileName` (`.<base>.<pid>.<hex8>.ssdrefresh.bak`) to `ReplaceFileW`; verify replaced file metadata against `orig_st` atomically afterwards — clean up backup when unchanged, or preserve BOTH versions on disk and raise `SourceModifiedError` naming the backup when a concurrent edit landed in the final window.
- **#03 (direct Move cluster budget):** Apply the same cluster-aligned TBW budget check to direct `NTFS Move` as to `hybrid` fallback.
- **#05 (subfolder-mounted volume):** Refuse to bind `VolumeMoveContext`, thermal guard, `Auto-TRIM`, or manual `run_trim` to the host drive letter when `real_root` is a subfolder mount (e.g. `C:\mnt\ssd\`).
- **#06 (close race during startup):** Re-check `self._closing` under `self._lock` before setting `_running = True`, clearing `_stop_event`, or spawning the worker thread (releasing the mutex cleanly if closing); return `bool` from `_shutdown_graceful()` and cancel window close (`return False`) if the worker is still alive.
- **#07 (partial Move cooldown double-count):** Subtract already-reported `mv_chunk_acc[0]` when accounting `partial_bytes` into `bytes_since_cooldown`.
- **#10 (root `os.scandir` error):** Propagate `OSError` when `os.lstat` / `os.scandir` fails on the scan root so a prior saved `DRY-RUN` queue is never wiped by an unreadable root.
- **#13 (missing constant):** Defined `ERROR_FILE_EXISTS = 80` alongside `ERROR_ALREADY_EXISTS = 183`.
- Cleaned remaining documentation discrepancies (stray `9.13` / `v99` temp filename, language-switch scope, observed `ReadFile` throughput vs NAND assumption).

## v9.15 WebView (2026-12-20)
Fixes all **12 findings** from the independent GPT 6.3 Astra regression audit (24/24 regression tests now pass) plus wording clarifications. In-app audit notice updated to **"Audited as of v9.15"** / **"Auditováno k verzi v9.15"**.
- **P0 Data-Loss Fixes:**
  - **#01:** Re-verify source `st_size`, `st_mtime_ns`, `st_ino`, `st_nlink <= 1`, and `StopRequested` before **every** `ReplaceFileW` retry attempt so a concurrent edit during retry backoff is never overwritten.
  - **#02:** Allocate unique per-attempt `.tmp` filenames (`.<base>.<pid>.<hex8>.ssdrefresh.tmp`) strictly with `CREATE_NEW` and track `tmp_created_by_us` — never touch, chmod, overwrite, or delete pre-existing `.ssdrefresh.tmp` files.
- **P1 High-Priority Fixes:**
  - **#03:** Recompute remaining TBW budget (aligned up to cluster size) before `hybrid` → `NTFS Move` fallback; leave the item in queue if budget is exhausted.
  - **#04:** Separate `refresh_single_file_replace()` success from post-Replace `os.lstat()` metadata logging so a metadata `WinError 5` never double-counts bytes or triggers a bogus fallback `Move`.
  - **#05:** Derive `target_drive_letter` uniformly from `real_root` / `final_target` across `VolumeMoveContext`, thermal guard, and `Auto-TRIM` (plus NTFS check on `Auto-TRIM` matching manual `run_trim`).
  - **#06:** Only set `_shutdown_done = True` once the worker thread has actually exited so subsequent `_shutdown_graceful()` calls continue waiting and cleaning up.
  - **#07:** Invoke mid-file `chunk_cb` inside both `refresh_single_file_replace()` and `move_file_via_ntfs()` so huge single files (e.g. `80 GiB`) trigger thermal checks and `32 GiB` / `10 s` SLC pauses mid-file while preserving remainder bytes.
  - **#08:** Normalize `/` → `\` in `normDriveVal()` and only auto-select `drives[0]` on startup when the saved target path is empty (preserving UNC paths, disconnected drives, and `D:/Folder`).
- **P2 & Polish Fixes:**
  - **#09:** Move `[NTFS API] ... cluster_size` log inside the `try:` block so `hybrid` → `replace` fallback never crashes with `AttributeError` when `vol_ctx` is `None`.
  - **#10:** Track `scan_completed_ok` so a `OneDrive`-blocked root or enumeration error never wipes the previous saved `DRY-RUN` queue.
  - **#11:** Account `effective_bytes` immediately after `move_file_via_ntfs()` succeeds (and log `moved_verify_stopped` if `StopRequested` interrupts post-Move SHA-256).
  - **#12:** Guard float-to-int `OverflowError` on `max_write_gb` / `min_size_mb` (e.g. `1e300`) before acquiring the disk mutex or setting `_running = True`.
  - Refined `ReplaceFileW 1177` recovery warning text (`check ACL / ADS / Object ID and stray ~RF*.tmp`) and `stop_job()` status wording during `TRIM`.
  - Updated READMEs to separate observed `ReadFile` throughput from the NAND charge-drift hypothesis, fix stray `9.13` references and temp filenames, and clarify that live language switches apply immediately to UI and new jobs.

## v9.14 WebView (2026-12-20)
Full 4-agent stability, controller-compatibility, data-integrity, and UI audit preparing **SSD Gentle Refresh** for public release. In-app audit notice updated to **"Audited as of v9.14"** / **"Auditováno k verzi v9.14"**.
- **Controller & Telemetry Compatibility:** Added `resolve_volume_info()` (mount points, `subst`, volume GUIDs, `fs_type`, `IOCTL_VOLUME_GET_VOLUME_DISK_EXTENTS` for Storage Spaces/spanned volumes), `SetErrorMode` + empty removable slot skipping + sibling partition dedup, strict bus-scoped IOCTL probing (NVMe Log `0x02`/Identify only on `NVMe`/`NVMe-oF`, ATA only on `SATA`/`ATA`, SAT-16 only on fixed `USB`/`SAS`), Admin `GENERIC_READ|GENERIC_WRITE` pass-through handles for SATA/USB SMART, ATA error status & all-`0x00`/`0xFF` rejection, Attr `231` strictly `media_type == "SSD"`, NVMe Log `0x02` descriptor validation (`p_type==3`, `p_dtype==2`, `p_len` bounds, non-clobber retry), fixed double-273 K subtraction (`allow_kelvin=False`), `0–115 °C` support, `SetupAPI`/`CfgMgr32` per-device bounds & `DEVPROP_TYPE_UINT32` checks, and hardened WMI PowerShell fallback (`-NonInteractive`, `DEVNULL`, 6 s timeout).
- **Concurrency & Locking:** Fixed `Global\SSDGentleRefresh_Disk_<N>` mutex DACL (`SY`/`BA` full, `AU` `SYNCHRONIZE|READ_CONTROL|MUTEX_MODIFY_STATE`) + **`OpenMutexW` fallback** before `Local\` so separate processes/elevations truly share the same `Global\` lock; added timeout cancellation (no leaked thread/mutex) and multi-disk `_MultiDiskMutexToken` rollback.
- **Engine & Data Integrity:** Added `FILE_ATTRIBUTE_INTEGRITY_STREAM` (ReFS) to `UNSUPPORTED_ATTR_MASK`; skipped `SetEndOfFile` pre-allocation on non-NTFS (`exFAT`/`FAT32`); dropped per-chunk `FILE_FLAG_WRITE_THROUGH` on `.tmp` (eliminates USB/DRAM-less FUA storms while keeping `FlushFileBuffers` + SHA-256 read-back); added `_win32_path_state()` so AV/access errors never trigger `os.replace` fallback after `ReplaceFileW`; added `FILE_FLAG_OPEN_REPARSE_POINT`, live attribute re-check, `win_tmp` symlink/hardlink unlink guard, `SeRestorePrivilege`/`SeSecurityPrivilege` best-effort, `ERROR_HANDLE_DISK_FULL`, UTF-16 `tmp_name` length check, `ERROR_HANDLE_EOF`, `MIN_P5_BLOCK_BYTES` scaling for `< 4 MiB` blocks, `confirm_slow_zone` shrink guard, `AlignedBuffer` bounds + `__del__`, `is_cloud_entry` `CLOUD_FILE_MASK` + Dropbox/Google Drive/iCloud/Nextcloud folder skipping, `load_done_log` UTF-8 BOM/finite/`normpath`, and `fsync` + `.tmp` cleanup in `_atomic_write_json`.
- **Backend API & Portability:** Added read-only install dir fallback to `%LOCALAPPDATA%\SSDGentleRefresh`, `_starting` race guard on `start_job`/`run_trim`, graceful `hybrid` → `v6 Replace` fallback (non-Admin/UNC/non-NTFS/`VolumeMoveContext` error), `run_trim` non-NTFS/UNC rejection + `Sysnative`/`System32` `defrag.exe` + safe `OEMCP` + `proc` cleanup, thermal guard 3× `None` streak + 15 min cap, atomic `toggle_pause`/`delete_history`, bounded `deque` `get_history`, cached `_queue_persisted`, `DRY-RUN` early-stop queue preservation, `reveal_in_explorer` `isdir` guard, surrogate-safe `copy_to_clipboard`, reserved-name profile guard, 50 MiB PNG cap, and idempotent `_shutdown_graceful`.
- **UI, Startup & Security:** Per-PID WebView2 user-data folder + `finally:` cleanup + `MessageBoxW` when WebView2 Runtime is missing; PID-scoped `EnumWindows` replacing `FindWindowW` (including language switch); Win10/11 DWM attribute build guards + theme-matched background + work-area window clamp; graph `niceStep`/`drawGraph` `Infinity`/`NaN` loop guard; `EZ` mode hides `.preset-grid` and never overwrites `Pro` config; ASPM-idle NVMe auto-profile fix; unified `media_errors > 0` badge + non-NTFS badge & warning; `driveTip` `z-index` below modals, hide on tab/modal/Escape, keyboard focus/Enter/Space; `0`-drive empty state; `escapeHtml` single quote; console level allowlist + hysteresis trim; `pollLoop` error backoff; and queue checkbox lock sync.

## v9.13 WebView (2026-12-19)
- Added top-bar **`EZ | Pro`** UI mode switcher (persisted in `ssd_gentle_refresh_config.json` as `"ui_mode"`). `EZ` hides advanced toggles and applies safe defaults without overwriting saved `Pro` preferences (`ez_defaults: true`).
- Added **auto-profile selection** on drive-card click in `EZ` mode (`OS C:` → 1000, `NVMe Gen5` → 3500, `Gen4` → 2500, `Gen3` → 1500, `SATA` → 250; `HDD` unchanged with warning).
- Replaced slow native `title` tooltip with an **instant styled S.M.A.R.T. hover popover** (`#driveTip`) showing device info, total read/written (TB), power-on hours, power cycles, unsafe shutdowns, media errors, and error log entries.
- Upgraded physical-disk lock to a true kernel **`Global\SSDGentleRefresh_Disk_<N>`** Win32 mutex (`CreateMutexW` with `Local\` fallback) on a dedicated holder thread plus in-process re-entrancy protection.
- Added automatic **S.M.A.R.T. health warnings** before `APPLY` (both confirmation modal and Operation Log).

## v9.12 WebView
- Fixed an HTML5 `<label>` bug on the **Thermal guard** row where two `<input>` elements inside one implicit `<label>` caused clicks to focus the `70 °C` box instead of toggling the switch.
- Status text now shows pure `SLC pause (10 s)...` when the thermal guard is turned off.

## v9.11 WebView
- Added color-coded S.M.A.R.T. health pills (`♥ %`) directly on drive cards.
- Extended NVMe Log Page `0x02` parsing (`tb_read`, `avail_spare_thresh`, `power_cycles`, `unsafe_shutdowns`, `error_log_entries`) and SATA/USB Attr `12`/`231` (non-HDD only).

## v9.10 WebView
- Added native 64-bit Win32 Unicode `copy_to_clipboard()` fixing Copy on WebView2 `about:blank`.
- Fixed progress bar completion so `approx`, `indeterminate`, and successful `TRIM` runs finish cleanly at `100.0 %` (and cancelled/failed `TRIM` shows `0.0 %`).
- Persisted `theme` (`dark`/`light`) in `ssd_gentle_refresh_config.json`, fixed `OneDrive` subfolder skipping, hardened CSV/PNG/`.jsonl`/`queue.json` validation, and removed 3 shadowed duplicate helper definitions.

## v9.9 WebView
- Universal SSD Support Pack: `SSD` vs `HDD` (`SeekPenalty(7)`), NVMe health metrics, SATA SMART (`SMART_RCV_DRIVE_DATA` / `ATA_PASS_THROUGH`), USB `SAT-16 (0x85)`, `3×2` quick profiles (`Gen3`, `SATA`), and read-only **`Diag`** modal report.

## v9.8 WebView
- Added `PCIe Gen3/4/5` badges (`SetupAPI` + `CfgMgr32`, no Admin required) and fixed missing temperatures on drives such as Kingston KC3000 / Phison E18 via NVMe Log Page `0x02` fallback.

## v9.7 WebView
- Full live **`CS | EN`** bilingual switcher (`I18N`), typed `InsufficientSpaceError`, bilingual readmes.

## v9.6 WebView
- Persistent interactive `DRY-RUN -> APPLY` queue, NVMe thermal guard (`70 °C`, `10 °C` hysteresis), disk lock, `Compare CSV`, graph X-zoom, custom profiles, `Auto` threshold probe, optional `Auto-TRIM`.

## v9.2 – v9.5 WebView
- Modern offline Edge WebView2 GUI over the audited v8.6 Win32/NTFS engine, `DRY-RUN -> APPLY` queue, percentage progress bar + ETA + TBW bar, NVMe temps, and `4Kn`/`512e` badges.

## v6.0 – v8.6 GUI
- Original `tkinter` releases establishing `FILE_FLAG_NO_BUFFERING` reads, `P5` detection, Anti-jitter, `v6 Safe Replace` (`ReplaceFileW` + SHA-256), `v7` NTFS Defrag API (`FSCTL_MOVE_FILE`), TBW cap, 32 GiB / 10s SLC cooldown, and B1–B11 audit fixes.
