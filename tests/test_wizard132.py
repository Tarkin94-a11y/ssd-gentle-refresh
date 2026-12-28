"""Synthetic plans and disk checks. Never execute a refresh."""
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import threading
from test_v100 import m


def candidate(i, avg=100, **flags):
    return dict(path=str(i), size=2**30, avg=avg, p5=20,
                metrics=dict(dict(threshold=1000,repeat=True), **flags))


class Wizard(unittest.TestCase):
    def test_includes_all(self):
        items=[candidate(0),candidate(1,500),candidate(2,busy=True),
               candidate(3,low_gain=True),candidate(4,repeat=False)]
        items[0]['enabled']=False
        details=m.wizard_summary(items,False,120)
        self.assertEqual(details['selection']['count'],5)
        self.assertEqual(details['selection']['cost'],5*2**30)
        self.assertFalse(items[0]['enabled'])

    def test_cap(self):
        for cap in (0,-1,121,True,None,float('nan'),float('inf')):
            with self.assertRaises(ValueError):m.wizard_summary([],False,cap)
        items=[candidate(0),candidate(1),candidate(2)]
        self.assertEqual(m.wizard_summary(items,False,1)['selection']['cost'],3*2**30)

    def test_no_gain(self):
        d=m.wizard_summary([candidate(1,2000)],False,120)
        self.assertEqual(d['selection']['estimated'],0)
        self.assertEqual(d['selection']['count'],1)

    def test_selective(self):
        c=candidate(0,cluster12=4096)
        c['ranges']=[(0,1)]
        d=m.wizard_summary([c],True,1)
        self.assertEqual(d['selection']['cost'],4096)

    def test_all_or_nothing(self):
        items=[candidate(0),candidate(1,busy=True)]
        items[1]['enabled']=False
        api=SimpleNamespace(_lock=threading.Lock(),_starting=False,_closing=False,_running=False,
            _dry_queue_ver=5,_review={'mode':'DRY-RUN'},_last_dry_candidates=items,
            _opt20={'selective':False},_save_dry_queue_locked=lambda: True,_dry_queue_summary_locked=lambda:{})
        for choice,cap in [('all',1),('recommended',2),('gentle',2)]:
            self.assertIn('error',m.AnalyticsAPI.review_result(api,choice,5,cap))
            self.assertFalse(items[1]['enabled'])
        r=m.AnalyticsAPI.review_result(api,'all',5,2)
        self.assertEqual(r['selection']['count'],2)
        self.assertTrue(all(c['enabled'] for c in items))

    def test_thermal(self):
        v=dict(real_root='X',is_ready=True,vol_guid='vol',drive_type=3,phys_nums=[1])
        cfg=dict(target='data',block_mb=16)
        with patch.object(m.os.path,'isdir',return_value=True), patch.object(m,'resolve_volume_info',return_value=v),patch.object(m,'acquire_physical_disk_mutex',return_value=('token',True)),patch.object(m,'release_physical_disk_mutex'),patch.object(m,'device12') as get:
            api=SimpleNamespace(_opt20={},_closing=False)
            get.return_value=dict(temp_c=60)
            self.assertEqual(m.probe_files131(api,cfg,3500)['reason'],'hot')
            get.return_value=dict(temp_c=60,crit_warning=1)
            self.assertEqual(m.probe_files131(api,cfg,3500)['reason'],'smart')

    def test_stale(self):
        api=SimpleNamespace(_lock=threading.Lock(),_starting=False,_closing=False,_running=False,_dry_queue_ver=5)
        self.assertIn('error',m.WizardAPI.wizard_check(api,'folder','guid',4))
        api._review={'mode':'DRY-RUN'}
        self.assertIn('error',m.AnalyticsAPI.review_result(api,'gentle',4,120))
