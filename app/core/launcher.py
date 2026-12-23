def game_sensitive12(path):
    parts=set(Path(os.path.normcase(path)).parts)
    return bool(parts & {'downloading','depotcache','appcache','compatdata','shadercache','userdata',
                         'webcache','manifests','.egstore','.battle.net','steamapps_temp','crashdumps'}
                or path.lower().endswith(('.acf','.manifest','.item','.vdf','.patch','.part','.resume',
                                         '.chunk','.mancpn','.egstore','.progress','.state','.torrent')))


def game_snapshot12(roots):
    # Compare launcher markers without modifying them or parsing user configuration.
    result={}
    for root in roots:
        for folder in (Path(root)/'steamapps',Path(root),*Path(root).parents):
            if folder.name.lower()=='steamapps' and folder.is_dir():
                for p in folder.glob('appmanifest_*.acf'):
                    st=p.lstat()
                    result[str(p)]=(st.st_size,st.st_mtime_ns,st.st_ino)
                break
        for name in ('.egstore','game.info','.build.info'):
            marker=Path(root)/name
            try:st=marker.lstat()
            except FileNotFoundError:continue
            result[str(marker)]=(st.st_size,st.st_mtime_ns,st.st_ino)
    return result


def watch_games12(run,force=False):
    if not getattr(run,'opt',{}).get('game_root') or not run.cfg['apply']:
        return
    roots=run.opt['game_roots']
    now=time.monotonic()
    try:
        if force or now>=getattr(run,'next_guard',0):
            if not game_guard(roots):
                raise MoveSafetyStop('Game / launcher · Steam, Epic, EA, Battle.net, GOG, Xbox, Ubisoft')
            run.next_guard=time.monotonic()+5
        if force or now>=getattr(run,'next_manifest',0):
            current=game_snapshot12(roots)
            if current!=getattr(run,'game_snapshot',current):
                raise MoveSafetyStop('Game manifest changed / Změna manifestu hry')
            run.game_snapshot=current
            run.data['launcher12']=dict(markers=len(current),checked=int(time.time()))
            run.next_manifest=time.monotonic()+1
    except OSError as exc:
        raise MoveSafetyStop('Game manifest · '+str(exc)) from exc
