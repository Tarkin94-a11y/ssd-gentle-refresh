"""Regression cases for v13.2.2. Disposable data only, no disk operations."""
from contextlib import closing
from pathlib import Path
from unittest.mock import patch, Mock
import sqlite3, tempfile, time, unittest
from test_v100 import m

class Audit1322(unittest.TestCase):
    def setUp(self):
        self.home=Path(self.enterContext(tempfile.TemporaryDirectory()))
        for key,value in dict(get_app_dir=str(self.home),is_admin=False,enable_privileges={}).items():
            self.enterContext(patch.object(m,key,return_value=value))
        self.enterContext(patch.object(m,'atexit',Mock()))
        self.api=m.RefreshBackendAPI()
        self.api._data_dir=str(self.home)

    def test_uncertain_without_serial(self):
        d=dict(temp_c=38,serial='',phys_num=9,media_type='SSD')
        with patch.dict(m._ata_retry,{9:(m._device_key132(d),time.monotonic()+120,True)}):
            self.assertTrue(m._ata_deferred(d))
            with self.assertRaises(m.MoveSafetyStop):m.write_gate113(d,True,'en')

    def test_dedup(self):
        with closing(m.x_db(self.api)) as db:
            for path in ['a','b','a','a']:
                m.v4_hold(db,'D',dict(path=path,expected='hash'),'SHA-256 mismatch')
            self.assertEqual(db.execute('select count(*) from integrity131').fetchone()[0],2)

    def test_interrupted_migration(self):
        with closing(m.x_db(self.api)) as db:
            db.execute('create table incident_pk132(disk text primary key,stamp,reason,sample)')
            db.execute("insert into incident_pk132 values('D','t','SHA-256 mismatch','{}')")
            db.commit()
        with closing(m.x_db(self.api)) as db:
            self.assertEqual(db.execute('select disk from integrity131').fetchone()[0],'D')
            db.execute('alter table files drop column extra')
        with self.assertRaises(sqlite3.DatabaseError):m.x_db(self.api)

    def test_wal_required(self):
        with closing(sqlite3.connect(':memory:')) as db:
            with self.assertRaises(sqlite3.OperationalError):m._init_db131(db)

    def test_incident_ui_data(self):
        with closing(m.x_db(self.api)) as db:
            db.execute("insert into files(run,path,extra,status) values('r','x','{}','refreshed')")
            for raw in ['[]','bad','null','{"origin":"r"}']:
                db.execute("insert into due(path,data,done) values('x',?,-2)",(raw,))
            e=m.effectiveness12(db,'r')
            self.assertEqual((e['mismatch'],e['details'][0][-1]),(1,'mismatch'))

    def test_worker_failure(self):
        for trim in (False,True):
            a=self.api
            a._running=True
            a._active_disk_mutex='mock'
            with patch.object(m,'set_prevent_sleep') as sleep,patch.object(m,'release_physical_disk_mutex') as release,patch.object(a,'_emit_log',side_effect=RuntimeError('test')):
                with self.assertRaises((KeyError,RuntimeError)):
                    if trim:a._worker_trim('X:')
                    else:a._worker_run({})
                release.assert_called_once_with('mock')
                self.assertFalse(a._running)
                sleep.assert_called_with(False)

    def test_volume(self):
        v=dict(phys_nums=[1],vol_guid='X',vol_serial=8,drive_type=3,fs_type='NTFS',real_root='X:\\',final_path='X:\\',is_ready=True)
        self.assertTrue(m._trim_volume1322(v,v,'X:'))
        for key,value in dict(phys_nums=[2],vol_serial=9,drive_type=2,real_root='D:\\',vol_guid='Y',is_ready=False,is_subst=True,fs_type='FAT32').items():
            self.assertFalse(m._trim_volume1322(dict(v,**{key:value}),v,'X:'))

    def test_names(self):
        for frag in (True,False):
            p=m._copy_path1322('X:\\'+'💾'*126,frag)
            self.assertLessEqual(len(Path(p).name.encode('utf-16-le')),510)

    def test_update_cleanup(self):
        stage=self.home/('sgr20.update-'+'c'*32)
        stage.mkdir()
        for name in ('Next.exe','Previous.exe','Restore.exe','ready','ready-'+'d'*32):
            (stage/name).touch()
        a=self.api
        a._shutdown_done=True
        a._install_plan=(self.home/'app.exe',stage,{},False,False)
        with patch.object(m,'_start_worker',side_effect=OSError('test')):
            with self.assertRaises(OSError):a._after_exit()
        self.assertFalse(stage.exists())

    def test_trend_failure(self):
        with closing(m.x_db(self.api)):pass
        with patch.object(m,'x_db',side_effect=sqlite3.DatabaseError('invalid')):
            self.assertIn('error',self.api.decline12(1))
            self.assertIn('error',self.api.lab_pending())

    def test_config_rollback(self):
        a=self.api
        old=a._config_data.copy()
        theme=a._theme
        with patch.object(a,'_save_config_file_locked',side_effect=OSError('test')):
            with self.assertRaises(OSError):a.set_theme('light')
            self.assertFalse(a.save_custom_profile('test',{})['ok'])
        self.assertEqual(a._config_data,old)
        self.assertEqual(a._theme,theme)

    def test_verify_start_failure(self):
        a=self.api
        with closing(m.x_db(a)) as db:
            db.execute("""insert into files(run,path,extra,status) values('r','file','{"verified12":true,"id_after12":[1],"digest12":"test"}','refreshed')""")
            db.commit()
        run=dict(mode='APPLY',disk='X',target='X:\\',data=dict(block=4,policy={}))
        with patch.object(m,'x_disk_report',return_value=run),patch.object(m,'resolve_volume_info',return_value=dict(vol_guid='X')),patch.object(a,'_start_job_inner',side_effect=RuntimeError('start')):
            self.assertIn('error',a.verify_refresh('r'))
        with closing(m.x_db(a)) as db:self.assertFalse(db.execute('select id from due where done=-3').fetchall())

    def test_one_nvme_read(self):
        with patch.object(m,'query_drive_telemetry',return_value=dict(bus_type='NVMe',phys_num=4)) as read,patch.object(m,'get_pcie_link_map',return_value={4:dict(cur_width=4)}):
            self.assertEqual(m.device12('X:\\')['pcie_cur_width'],4)
            read.assert_called_once()

    def test_probing(self):
        a=self.api
        a._probing=True
        self.assertFalse(a.reset_defaults()['ok'])
        self.assertIn('error',a.update_preferences(True))
        self.assertIn('error',a.plan_budget(1,''))
        self.assertFalse(a.clear_dry_queue(a._dry_queue_ver)['ok'])
