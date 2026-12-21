"""Offline update checks. No external requests and no execution of downloaded files."""
from pathlib import Path
from unittest.mock import patch
import io,hashlib,runpy,tempfile,unittest,json
m=runpy.run_path(str(Path(__file__).with_name('test_v100.py')))['m']
real_open=m.update_open
class Reply(io.BytesIO):
    status=200

class Updates(unittest.TestCase):
    def setUp(self):
        self.payload=b'example for checksum tests only'
        self.sha=hashlib.sha256(self.payload).hexdigest()
        self.dir=Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.name='SSDGentleRefresh_v11.1.exe'
        self.url='https://github.com/'+m.RELEASE_REPO+'/releases/download/v11.1/'+self.name
        self.asset=dict(name=self.name,digest='sha256:'+self.sha,size=len(self.payload),browser_download_url=self.url,state='uploaded')
        self.meta=dict(tag_name='v11.1',immutable=True,draft=False,prerelease=False,body='Notes',assets=[self.asset])
        self.client=self.enterContext(patch.object(m,'update_open',side_effect=self.request))
    def request(self,url):
        if url==m.RELEASE_API:return Reply(json.dumps(self.meta).encode())
        self.assertEqual(url,self.url)
        return Reply(self.payload)
    def reject(self):
        self.assertRaises(ValueError,m.verified_download,'v11.1',self.dir,self.sha)
        self.assertFalse(list(self.dir.iterdir()))
    def test_valid(self):
        self.assertEqual(m.latest_release()['notes'],'Notes')
        result=Path(m.verified_download('v11.1',self.dir,self.sha))
        self.assertEqual(result.read_bytes(),self.payload)
        self.assertEqual(result.name,self.name)
    def test_local_update(self):
        with patch.dict(m.os.environ,LOCALAPPDATA=str(self.dir)):
            folder=m.update_directory()
            self.assertEqual(Path(folder),self.dir/'SSDGentleRefresh'/'Updates')
            dest=m.verified_download('v11.1',folder,self.sha)
            with open(dest+':Zone.Identifier') as stream:
                self.assertIn('ZoneId=3',stream.read())
            Path(dest).write_bytes(b'X'*len(self.payload))
            self.assertRaises(ValueError,m.verify_saved_update,dest,m.latest_release())
    def test_no_local_directory(self):
        with patch.dict(m.os.environ,LOCALAPPDATA=''):
            self.assertRaises(PermissionError,m.update_directory)
    def test_mismatch(self):
        self.payload=b'X'*len(self.payload)
        self.reject()
    def test_length(self):
        for size in (0,-1,len(self.payload)+1,len(self.payload)-1,m.MAX_UPDATE+1):
            self.asset.update(size=size)
            self.reject()
    def test_changed_release(self):
        self.meta.update(tag_name='v11.2')
        self.reject()
    def test_changed_digest(self):
        self.asset.update(digest='sha256:'+'1'*64)
        self.reject()
        self.assertEqual(self.client.call_count,1)
    def test_overwrite(self):
        dest=self.dir/self.name
        dest.write_bytes(b'original')
        self.assertRaises(FileExistsError,m.verified_download,'v11.1',self.dir,self.sha)
        self.assertEqual(dest.read_bytes(),b'original')
    def test_downgrade(self):
        for tag in ('v9.19.11','v10.0','v10.0.0','v11.1-beta','../v11.1'):
            self.assertRaises(ValueError,m.verified_download,tag,self.dir)
        self.client.assert_not_called()
    def test_wrong_url(self):
        self.asset.update(browser_download_url='https://example.org/'+self.name)
        self.reject()
    def test_duplicate(self):
        self.meta['assets'].append(self.asset)
        self.reject()
    def test_no_digest(self):
        self.asset.pop('digest')
        self.reject()
    def test_release_flags(self):
        for key in ('draft','prerelease','immutable'):
            self.meta[key]=not self.meta[key]
            self.reject()
            self.meta[key]=not self.meta[key]
    def test_current(self):
        self.meta.update(tag_name='v10.0')
        self.assertFalse(m.latest_release()['newer'])
    def test_redirect(self):
        req=m.urllib.request.Request(self.url)
        handler=m.UpdateRedirect()
        for url in ('http://release-assets.githubusercontent.com/file','https://example.org/file'):
            self.assertRaises(ValueError,handler.redirect_request,req,None,302,'',{},url)
        dest='https://release-assets.githubusercontent.com/file'
        self.assertEqual(handler.redirect_request(req,None,302,'',{},dest).full_url,dest)
    def test_private(self):
        self.client.side_effect=m.urllib.error.HTTPError(m.RELEASE_API,404,'',{},None)
        api=object.__new__(m.RefreshBackendAPI)
        api._lang='en'
        self.assertIn('private',api.release_info()['error'])
    def test_busy_or_diagnostic(self):
        api=object.__new__(m.RefreshBackendAPI)
        api._lang='en'
        api._lock=m.threading.Lock()
        api._starting=api._closing=False
        for busy in [True,False]:
            api._running=busy
            api._opt20=dict(diagnostic=not busy)
            self.assertIn('error',api.release_info('v11.1',self.sha))
        self.client.assert_not_called()
    def test_options(self):
        api=object.__new__(m.RefreshBackendAPI)
        api._data_dir=str(self.dir)
        api._lock=m.threading.Lock()
        api._running=api._starting=api._closing=False
        api._opt20=m.x_manifest(api)
        self.assertFalse(api._opt20['check_updates'])
        self.assertTrue(api.update_preferences(True,'v11.1')['ok'])
        saved=m.x_manifest(api)
        self.assertTrue(saved['check_updates'])
        self.assertEqual(saved['skipped_release'],'v11.1')
    def test_anonymous(self):
        with patch.object(m.urllib.request,'build_opener') as opener:
            real_open(m.RELEASE_API)
            req=opener.return_value.open.call_args.args[0]
            self.assertEqual(req.full_url,'https://api.github.com/repos/Tarkin94-a11y/ssd-gentle-refresh/releases/latest')
            self.assertIsNone(req.get_header('Authorization'))
if __name__=='__main__':unittest.main(verbosity=2)
