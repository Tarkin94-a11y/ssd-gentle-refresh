import csv
import os
import shutil
import time
from app.backup.windows import x_smart
from app.core.locks import acquire_physical_disk_mutex, release_physical_disk_mutex
from app.core.paths import check_pause_and_stop, display_path, to_win32_path
from app.core.safety import (
    queue_volume, read_temperature131, warn_read113, x_fingerprint, x_health,
)
from app.core.scanner import scan_file_blocks
from app.core.windows import (
    AlignedBuffer, CLOUD_FILE_MASK, FILE_ATTRIBUTE_OFFLINE, FILE_ATTRIBUTE_REPARSE_POINT,
    MoveSafetyStop, SourceModifiedError, StopRequested, _tr, get_local_drive_letter,
    resolve_volume_info, set_prevent_sleep,
)

def wide_tree(root,check,seen):
    stack=[to_win32_path(root)]
    while stack:
        folder=stack.pop()
        check(folder)
        try:
            attrs=os.lstat(folder).st_file_attributes
            if attrs & (FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK):
                yield folder,None,'cloud_dir'
                continue
            if attrs & FILE_ATTRIBUTE_REPARSE_POINT:
                yield folder,None,'redirect_dir'
                continue
            with os.scandir(folder) as entries:
                for e in entries:
                    check(e.path)
                    try:
                        st=e.stat(follow_symlinks=False)
                        flags=st.st_file_attributes
                        directory=bool(flags & 0x10)
                        if flags & (FILE_ATTRIBUTE_OFFLINE|CLOUD_FILE_MASK):
                            yield e.path,st,'cloud_dir' if directory else 'cloud'
                        elif flags & FILE_ATTRIBUTE_REPARSE_POINT:
                            yield e.path,st,'redirect_dir' if directory else 'redirect'
                        elif directory:
                            stack.append(e.path)
                        elif not st.st_size:
                            yield e.path,st,'empty'
                        else:
                            st=os.lstat(e.path)
                            key=(st.st_dev,st.st_ino)
                            if st.st_nlink>1 and st.st_ino and key in seen:
                                yield e.path,st,'duplicate'
                            else:
                                yield e.path,st,''
                    except OSError:
                        yield e.path,None,'metadata'
        except OSError:
            yield folder,None,'directory'

def wide_worker(api,root,volume,threshold,block,thermal):
    from app.core.windows import worker_privileges
    with worker_privileges(api) as privileges:
        return _wide_read(api,root,volume,threshold,block,thermal,privileges)


def _wide_read(api,root,volume,threshold,block,thermal,privileges):
    lang=api._lang
    tr=lambda cs,en:_tr(lang,cs,en)
    stats=api._empty_stats()
    counts={}
    token=buf=stream=None
    last=guard_at=0
    used=0
    finished=False
    status=tr('Nedokončeno','Incomplete')
    path=root
    def tick(current):
        nonlocal last,guard_at
        check_pause_and_stop(api._stop_event,api._pause_event)
        now=time.monotonic()
        if now>=guard_at:
            guard_at=now+8
            v=resolve_volume_info(root)
            if queue_volume(v)!=queue_volume(volume) or v['phys_nums']!=volume['phys_nums']:
                raise RuntimeError(tr('Svazek se změnil','Volume changed'))
            volume_root=volume.get('real_root') or root
            if len(volume_root)>3:raise MoveSafetyStop('Unknown telemetry volume')
            d=x_smart(get_local_drive_letter(volume_root))
            warn_read113(api,d,stats)
            read_temperature131(api,d,stats,thermal)
            if x_health(d):
                raise RuntimeError('SMART / '+str(thermal)+' °C')
        if now-last>=.25:
            last=now
            with api._lock:
                api._current_file=display_path(current)
                api._stats=dict(stats)
                api._progress.update(skipped_bytes=sum(b for _,b in counts.values()),skipped=sum(n for n,_ in counts.values()),done_bytes=stats['scanned_bytes'],used_bytes=used,files_done=stats['scanned_files'])
    try:
        set_prevent_sleep(True)
        token,ok=acquire_physical_disk_mutex(volume['phys_nums'][0])
        if not ok or not token:raise RuntimeError('Disk busy')
        tick(root)
        if os.path.dirname(root)==root:
            used=shutil.disk_usage(root).used
        buf=AlignedBuffer(block)
        with api._csv_lock:
            stream=open(api._tmp_csv_path,'w',encoding='utf-8-sig',errors='replace',newline='')
            api._active_csv_file=stream
            writer=csv.writer(stream,delimiter=';')
            writer.writerow('index cum_gib size_mib avg_mb_s p5_mb_s after_avg_mb_s status engine path'.split())
        api._reset_graph(threshold,root)
        api._emit_log(tr('Všechny dostupné soubory · pouze čtení · beze změny fronty','All accessible files · read only · queue unchanged')+' · '+root+'\n')
        seen=set()
        for path,st,reason in wide_tree(root,tick,seen):
            name=display_path(path)
            size=st.st_size if st else 0
            avg=p5=None
            if not reason:
                if os.path.normcase(name)==os.path.normcase(api._tmp_csv_path):
                    reason='report'
                else:
                    try:
                        fp=x_fingerprint(st)
                        avg,p5,_,n,_=scan_file_blocks(path,buf,block,api._stop_event,api._pause_event,
                            use_backup_semantics=bool(privileges.get('SeBackupPrivilege')),
                            file_size_hint=size,progress_cb=lambda *_:tick(path),lang=lang,scan_identity=fp,wide_read=True)
                        if n!=size or x_fingerprint(os.lstat(path))!=fp:
                            raise SourceModifiedError('Changed')
                    except SourceModifiedError:reason='changed'
                    except OSError as exc:
                        code=getattr(exc,'winerror',None)
                        if code in (23,1117,1167,1392,1393):raise RuntimeError(str(exc)) from exc
                        if code in (5,32,33):reason='locked'
                        else:
                            reason='read_error'
                            stats['errors']+=1
            if reason:
                avg=p5=None
                count,amount=counts.get(reason,(0,0))
                counts[reason]=(count+1,amount+size)
                if reason.startswith('cloud'):stats['cloud_skipped']+=1
                if reason=='locked':stats['locked_read_skipped']+=1
                if reason=='duplicate':stats['hardlink_dedup']+=1
            else:
                if st.st_nlink>1 and st.st_ino:seen.add((st.st_dev,st.st_ino))
                stats['scanned_files']+=1
                stats['scanned_bytes']+=size
                # Avoid classifying tiny files as refresh candidates based on open latency.
                cold=size>=block and (avg<threshold or p5<threshold*.6)
                if cold:
                    stats['cold_files']+=1
                    stats['cold_bytes']+=size
                reason='cold' if cold else 'ok'
                api._add_graph_point(dict(id=stats['scanned_files'],path=name,size_mib=size/2**20,
                    cum_gib=stats['scanned_bytes']/2**30,avg=avg,p5=p5,after_avg=None,status=reason,engine='Scan'))
            with api._csv_lock:
                with api._lock:
                    api._csv_row_count+=1
                    row_no=api._csv_row_count
                writer.writerow([row_no,round(stats['scanned_bytes']/2**30,6),round(size/2**20,6),
                    avg,p5,None,reason,'Scan',name])
        finished=True
        status=tr('Průchod dokončen','Traversal finished') if not counts else tr('Dokončeno s výlukami','Finished with exclusions')
    except StopRequested:status=tr('Zastaveno','Stopped')
    except Exception as exc:
        stats['errors']+=1
        status=tr('Nedokončeno · ','Incomplete · ')+str(exc)
    finally:
        set_prevent_sleep(False)
        if stream is not None:
            with api._csv_lock:
                api._active_csv_file=None
                try:stream.close()
                except OSError:status+=' · CSV error'
        if buf:buf.close()
        if token:release_physical_disk_mutex(token)
        labels=dict(directory=('Nepřístupné složky','Inaccessible folders'),metadata=('Nedostupná metadata','Unavailable metadata'),
            cloud=('Offline soubory','Offline files'),cloud_dir=('Offline složky','Offline folders'),
            redirect=('Odkazy / řízené soubory','Reparse files'),redirect_dir=('Odkazy / řízené složky','Reparse folders'),
            empty=('Prázdné soubory','Empty files'),duplicate=('Další pevné odkazy','Extra hard links'),
            report=('Aktivní CSV','Active CSV'),locked=('Zamčeno / odepřeno','Locked / access denied'),
            changed=('Změněno','Changed'),read_error=('Chyba čtení','Read error'))
        inaccessible=sum(counts.get(k,(0,0))[0] for k in ('directory','cloud_dir','redirect_dir','metadata'))
        for key,(num,n) in sorted(counts.items()):
            val='' if key in ('directory','metadata','cloud_dir','redirect_dir','duplicate') else f' · {n/2**30:.3f} GiB'
            api._emit_log(tr(*labels[key])+f' · {num}'+val+'\n','warn')
        omitted=sum(n for k,(_,n) in counts.items() if k not in ('duplicate','directory','metadata','cloud_dir','redirect_dir'))
        summary=tr('Přečteno','Read')+f" {stats['scanned_files']} · {stats['scanned_bytes']/2**30:.2f} GiB"
        api._emit_log(status+' · '+summary+'\n'+tr('Nezměřené soubory se známou velikostí','Unmeasured files of known size')+f' · {omitted/2**30:.3f} GiB\n'+
            tr('Složky a položky neznámé velikosti','Folders and entries of unknown size')+f' · {inaccessible}\n'+
            tr('Podrobnosti v Export CSV. Fronta obnovy se nezměnila.','See Export CSV for details. Refresh queue unchanged.')+'\n','info')
        with api._lock:
            api._progress.update(mode='all_files',done_bytes=stats['scanned_bytes'],used_bytes=used,files_done=stats['scanned_files'],
                                 skipped_bytes=sum(b for _,b in counts.values()),skipped=sum(n for n,_ in counts.values()),unknown=inaccessible,finished=finished,pct=None)
            api._stats=stats
            api._status=status+' · '+summary+(' · '+stats['thermal_unknown'] if stats.get('thermal_unknown') else '')
            api._current_file=''
            api._running=False
            api._worker_thread=None
            api._job_kind=''
            api._pause_event.clear()
