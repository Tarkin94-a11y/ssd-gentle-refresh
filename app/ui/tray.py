"""Windows notification area. Native objects live on the WebView2 form thread."""


class WindowsTray:
    def __init__(self, form, api, icon_path):
        from System import Action
        from System.Drawing import Icon
        from System.Windows.Forms import ContextMenuStrip, NotifyIcon, Timer, MouseButtons, FormWindowState
        self.form, self.api = form, api
        self.action, self.states, self.left = Action, FormWindowState, MouseButtons.Left
        self.visible_before = form.WindowState
        self.was_running = False
        self.disposed = False
        self.icon = NotifyIcon()
        self.menu = ContextMenuStrip()
        self.timer = Timer()
        self.image = None
        try:
            self.image = Icon(icon_path) if icon_path else form.Icon.Clone()
            self.icon.Icon = self.image
            self.status = self.menu.Items.Add('SSD Gentle Refresh')
            self.status.Enabled = False
            self.open_item = self.menu.Items.Add('Open')
            self.pause_item = self.menu.Items.Add('Pause')
            self.exit_item = self.menu.Items.Add('Exit')
            self.open_item.Click += self.restore
            self.pause_item.Click += self.pause
            self.exit_item.Click += self.exit
            self.icon.ContextMenuStrip = self.menu
            self.icon.MouseClick += self.click
            self.icon.BalloonTipClicked += self.restore
            self.timer.Interval = 1000
            self.timer.Tick += self.tick
            form.FormClosed += self.dispose
        except Exception:
            self.dispose()
            raise

    @staticmethod
    def shell_available():
        import ctypes
        find = ctypes.WinDLL('user32').FindWindowW
        find.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
        find.restype = ctypes.c_void_p
        return bool(find('Shell_TrayWnd', None))

    def snapshot(self):
        api = self.api
        if not api._lock.acquire(False):
            return None
        try:
            return (api._lang, api._running, api._job_kind, api._pause_event.is_set(),
                    api._progress.get('pct'), api._starting or api._probing or api._closing
                    or api._windows_cancel is not None or api._checking_start,
                    api._stop_event.is_set())
        finally:
            api._lock.release()

    def refresh(self):
        snap = self.snapshot()
        if snap is None:
            self.exit_item.Enabled = self.pause_item.Enabled = False
            return
        lang, running, kind, paused, pct, busy, stopping = snap
        cs = lang == 'cs'
        title = 'SSD Gentle Refresh'
        label = 'Připraveno' if cs else 'Ready'
        if busy:
            label = 'Probíhá kontrola' if cs else 'Busy'
        if running:
            label = {'dry':'Scan','apply':'Refresh','apply_queue':'Refresh','trim':'TRIM',
                     'lba':'LBA','sample':'Quick Scan','benchmark':'Benchmark'}.get(kind, 'Běží' if cs else 'Running')
            if stopping:
                label = 'Zastavuji' if cs else 'Stopping'
            elif paused:
                label = 'Pozastaveno' if cs else 'Paused'
            if isinstance(pct,(float,int)) and 0 <= pct <= 100:
                label += f' · {pct:.1f} %'
        self.status.Text = self.icon.Text = title+' · '+label
        self.open_item.Text = 'Zobrazit okno' if cs else 'Show window'
        self.pause_item.Text = ('Pokračovat' if cs else 'Resume') if paused else ('Pozastavit' if cs else 'Pause')
        self.pause_item.Enabled = running and not (busy or stopping) and kind in ('dry','apply','apply_queue')
        self.exit_item.Text = 'Ukončit' if cs else 'Exit'
        self.exit_item.Enabled = not (busy or running)
        if self.was_running and not running and not busy and not self.form.Visible:
            self.icon.BalloonTipTitle = title
            self.icon.BalloonTipText = ('Úloha skončila. Kliknutím zobrazíš výsledek.' if cs
                                        else 'Task ended. Click to review the result.')
            self.icon.ShowBalloonTip(4000)
        self.was_running = running or (busy and self.was_running)

    def hide(self):
        if self.disposed or not self.shell_available() or self.api._closing or self.api._checking_start:
            return False
        self.visible_before = self.form.WindowState
        self.refresh()
        try:
            self.icon.Visible = True
            if not self.icon.Visible:
                raise RuntimeError("Tray icon unavailable")
            self.timer.Start()
            self.form.Hide()
            return True
        except Exception:
            try:
                self.timer.Stop()
            finally:
                try:
                    self.icon.Visible = False
                finally:
                    if not self.form.IsDisposed and not self.form.Visible:
                        self.form.Show()
            return False

    def tick(self, *_):
        if self.disposed:
            return
        try:
            if not self.shell_available():
                self.restore()
            else:
                self.refresh()
        except Exception:
            self.restore()

    def click(self, sender, event):
        if event.Button == self.left:
            self.restore()

    def restore(self, *_):
        if self.disposed:
            return
        self.form.Show()
        self.form.WindowState = (self.states.Maximized if self.visible_before == self.states.Maximized
                                 else self.states.Normal)
        self.form.Activate()
        self.timer.Stop()
        self.icon.Visible = False
        self.was_running = False

    def pause(self, *_):
        snap = self.snapshot()
        if snap and snap[1] and snap[2] in ('dry','apply','apply_queue') and not (snap[5] or snap[6]):
            self.api.toggle_pause(tray=True)
            self.tick()

    def exit(self, *_):
        snap = self.snapshot()
        if not snap or snap[1] or snap[5]:
            return
        self.restore()
        # Form.Close follows pywebview's normal closing callback and update checks.
        self.form.BeginInvoke(self.action(self.form.Close))

    def dispose(self, *_):
        if self.disposed:
            return
        self.disposed = True
        self.timer.Stop()
        self.icon.Visible = False
        for obj in (self.timer,self.icon,self.menu,self.image):
            if obj is not None:
                obj.Dispose()


def hide_in_tray(api, form, icon_path):
    from System import Action
    result = {'ok':False}
    def hide():
        try:
            if api._tray is None:
                api._tray = WindowsTray(form, api, icon_path)
            result['ok'] = api._tray.hide()
        except Exception:
            if not form.IsDisposed and not form.Visible:
                form.Show()
    form.Invoke(Action(hide))
    return result
