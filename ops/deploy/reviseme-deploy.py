#!/usr/bin/env python3
"""Root-owned deploy gate for ReviseMe. Never deploy from an unverified workflow."""
import fcntl
import hashlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

REPO='https://github.com/kevseraslan/as-l.git'
API='https://api.github.com/repos/kevseraslan/as-l'
ROOT=Path('/root/as-l')
STATE_ROOT=Path('/root/.local/state/reviseme-cicd')
BARE=STATE_ROOT/'source.git'
STATE=STATE_ROOT/'state.json'
BACKUPS=Path('/root/backups/reviseme')
BACKUP_TOOL=Path('/usr/local/lib/reviseme-cicd/backup.py')
SERVICES=('reviseme-web.service','reviseme-scheduler.service')
ARCHIVE_PATHS=('app.py','config.py','wsgi.py','run_scheduler.py','resend_mail.py',
               'requirements.txt','requirements-postgresql.txt','migrations_postgresql',
               'templates','static/css','static/js','static/images','static/subjects')
FIXED_NAMES={'app.py','config.py','wsgi.py','run_scheduler.py','resend_mail.py'}
LOCKED_NAMES={'requirements.txt','requirements-postgresql.txt'}
SAFE_PREFIXES=('templates/','static/css/','static/js/','static/images/','static/subjects/')
LOCKED_PREFIXES=('migrations_postgresql/',)
IGNORED_PREFIXES=('docs/','tests/','scripts/','.github/','ops/deploy/')
IGNORED_NAMES={'README.md','.gitignore'}


def fail(message):
    raise RuntimeError(message)


def run(args, *, data=None, timeout=120):
    result=subprocess.run(args,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,
                          env=dict(os.environ, GIT_TERMINAL_PROMPT='0', GIT_CONFIG_NOSYSTEM='1'))
    if result.returncode:
        fail('command failed: '+Path(args[0]).name)
    return result.stdout


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def safe_kind(name):
    p=PurePosixPath(name)
    if p.is_absolute() or not p.parts or any(x in ('.','..') for x in p.parts):return None
    if p.suffix.lower() in ('.db','.sqlite','.sqlite3','.csv','.env','.pem','.key'):return None
    if name in FIXED_NAMES or name.startswith(SAFE_PREFIXES):return 'runtime'
    if name in LOCKED_NAMES or name.startswith(LOCKED_PREFIXES):return 'locked'
    return None


def harmless_change(name):
    return name in IGNORED_NAMES or name.startswith(IGNORED_PREFIXES)


def check_local_path(root,name):
    if safe_kind(name) is None:fail('forbidden release path')
    current=root
    for part in PurePosixPath(name).parts:
        current=current/part
        if current.is_symlink():fail('symlink in deployment path')
    return current


def api_json(path):
    request=urllib.request.Request(API+path,headers={'Accept':'application/vnd.github+json','User-Agent':'reviseme-deploy-gate'})
    with urllib.request.urlopen(request,timeout=15) as result:
        return json.load(result)


def verify_run(sha,run_id,attempt):
    run_info=api_json('/actions/runs/'+run_id+'/attempts/'+attempt)
    if (run_info.get('head_sha')!=sha or run_info.get('head_branch')!='main'
            or run_info.get('event') not in ('push','workflow_dispatch')
            or str(run_info.get('path','')).split('@')[0]!='.github/workflows/reviseme-production.yml'):
        fail('workflow run does not match approved commit and branch')
    jobs=api_json('/actions/runs/'+run_id+'/attempts/'+attempt+'/jobs?per_page=100').get('jobs',[])
    expected={'Test (sqlite)','Test (postgresql)'}
    passed={j.get('name') for j in jobs if j.get('status')=='completed' and j.get('conclusion')=='success'}
    if not expected.issubset(passed):fail('required GitHub test jobs did not pass')


def stage_archive(sha,staging):
    tarbytes=run(['git','--git-dir',str(BARE),'archive','--format=tar',sha,'--',*ARCHIVE_PATHS],timeout=120)
    total=0;files={}
    with tarfile.open(fileobj=io.BytesIO(tarbytes),mode='r:') as tar:
        for member in tar:
            if member.isdir():continue
            name=member.name
            if not member.isfile() or safe_kind(name) is None or name in files:fail('unsafe archive entry')
            if member.size>16*1024*1024:fail('release file too large')
            total+=member.size
            if total>128*1024*1024 or len(files)>5000:fail('release archive limit')
            dest=check_local_path(staging,name)
            dest.parent.mkdir(parents=True,exist_ok=True)
            with tar.extractfile(member) as source, dest.open('xb') as out:shutil.copyfileobj(source,out)
            files[name]=digest(dest)
    if not set(FIXED_NAMES|LOCKED_NAMES).issubset(files):fail('incomplete runtime archive')
    if not any(n.startswith('migrations_postgresql/') for n in files):fail('missing PostgreSQL migration chain')
    return files


def validate_plan(previous, proposed, root):
    for name in set(previous)|set(proposed):
        target=check_local_path(root,name)
        exists=target.exists()
        if exists and not target.is_file():fail('non-regular runtime path')
        actual=digest(target) if exists else None
        old=previous.get(name)
        new=proposed.get(name)
        if old is not None and actual!=old:fail('live code differs from last deployed manifest: '+name)
        if old is None and exists and actual!=new:fail('new managed path already exists with different content: '+name)
        if safe_kind(name)=='locked' and (old!=new or actual!=new):fail('dependency or migration changes require a separate release')
    return sorted(name for name in set(previous)|set(proposed) if previous.get(name)!=proposed.get(name))


def validate_initial(proposed,root):
    for name,expected in proposed.items():
        target=check_local_path(root,name)
        if not target.is_file() or digest(target)!=expected:fail('production baseline does not match candidate: '+name)


def health():
    for unit in SERVICES:run(['systemctl','is-active','--quiet',unit],timeout=10)
    for url in ('http://127.0.0.1:8081/health/ready','https://revisemee.com/health/ready','https://www.revisemee.com/health/ready'):
        request=urllib.request.Request(url,headers={'User-Agent':'reviseme-deploy-health'})
        with urllib.request.urlopen(request,timeout=10) as response:
            if response.status!=200:fail('readiness status')


def wait_health():
    for attempt in range(15):
        try:health();return
        except Exception:
            if attempt==14:raise
            time.sleep(2)


def stop_services():
    run(['systemctl','stop',SERVICES[0]],timeout=45)
    for i in range(20):
        n=run(['docker','exec','reviseme-pg','psql','-U','reviseme_cluster_admin','-d','reviseme','-Atqc',
               'SELECT count(*) FROM "RecoveryJobs" WHERE "Status"=\'processing\''],timeout=20).strip()
        if n==b'0':break
        time.sleep(2)
    else:fail('recovery queue still processing')
    run(['systemctl','stop',SERVICES[1]],timeout=45)


def verify_backup(output):
    match=re.search(rb'automated-\d{8}T\d{6}Z',output)
    if not match:fail('backup path missing')
    folder=BACKUPS/match.group().decode()
    manifest=json.loads((folder/'manifest.json').read_text())
    for name,metadata in manifest['files'].items():
        if name not in ('reviseme.dump','private_uploads.tar.gz'):fail('unexpected backup member')
        p=folder/name
        if p.stat().st_size!=metadata['size_bytes'] or digest(p)!=metadata['sha256']:fail('backup digest mismatch')
    with (folder/'reviseme.dump').open('rb') as stream:
        p=subprocess.run(['docker','exec','-i','reviseme-pg','pg_restore','--list'],stdin=stream,
                         stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=120)
        if p.returncode:fail('backup archive cannot be listed')
    with tarfile.open(folder/'private_uploads.tar.gz','r:gz') as archive:
        for item in archive:
            if item.isfile():
                with archive.extractfile(item) as stream:
                    while stream.read(1024*1024):pass
    return folder


def write_state(sha,files):
    temp=STATE.with_name('state.'+uuid.uuid4().hex+'.tmp')
    fd=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w') as stream:
        json.dump({'commit':sha,'files':files},stream,sort_keys=True)
        stream.flush();os.fsync(stream.fileno())
    os.replace(temp,STATE)


def apply_files(root,staging,changes,proposed):
    for name in changes:
        target=check_local_path(root,name)
        if name not in proposed:
            target.unlink()
        else:
            target.parent.mkdir(parents=True,exist_ok=True,mode=0o755)
            if target.is_symlink():fail('unsafe runtime destination')
            shutil.copyfile(staging/name,target)
            if digest(target)!=proposed[name]:fail('deployed file digest mismatch')


def restore_files(root,snapshot_files,changes,proposed):
    for name in changes:
        target=check_local_path(root,name);saved=snapshot_files/name
        if saved.exists():
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(saved,target)
        elif target.exists():
            if digest(target)!=proposed[name]:fail('new file changed during rollback')
            target.unlink()


def main():
    if os.geteuid()!=0 or len(sys.argv)!=4:fail('restricted deployment invocation required')
    sha,run_id,attempt=sys.argv[1:]
    if not re.fullmatch(r'[0-9a-f]{40}',sha) or not re.fullmatch(r'[0-9]{1,20}',run_id) or not re.fullmatch(r'[0-9]{1,4}',attempt):fail('invalid deployment arguments')
    STATE_ROOT.mkdir(mode=0o700,parents=True,exist_ok=True)
    if STATE_ROOT.stat().st_uid!=0 or STATE_ROOT.stat().st_mode & 0o077:fail('deployment state permissions')
    with (STATE_ROOT/'deploy.lock').open('a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:fail('another ReviseMe deployment is active')
        verify_run(sha,run_id,attempt)
        if not BARE.exists():run(['git','init','--bare',str(BARE)])
        run(['git','--git-dir',str(BARE),'fetch','--no-tags',REPO,'+refs/heads/main:refs/remotes/origin/main'],timeout=180)
        current=run(['git','--git-dir',str(BARE),'rev-parse','refs/remotes/origin/main']).decode().strip()
        if current!=sha:fail('commit is no longer the current main branch')
        stage=STATE_ROOT/('stage-'+uuid.uuid4().hex);stage.mkdir(mode=0o700)
        changed=[];snapshot=None;stopped=False;applied=False
        try:
            proposed=stage_archive(sha,stage)
            old_state=json.loads(STATE.read_text()) if STATE.exists() else None
            if old_state:
                previous=old_state['files']
                if not re.fullmatch(r'[0-9a-f]{40}',old_state.get('commit','')):fail('invalid previous deployment state')
                diff=run(['git','--git-dir',str(BARE),'diff','--name-only','-z',old_state['commit'],sha]).split(b'\0')
                for item in diff:
                    if item:
                        name=item.decode()
                        if safe_kind(name) is None and not harmless_change(name):fail('unsupported changed path: '+name)
                changed=validate_plan(previous,proposed,ROOT)
            else:
                validate_initial(proposed,ROOT)
                previous=proposed
            health()
            if not changed:
                write_state(sha,proposed)
                print('PASS: ReviseMe runtime unchanged; readiness passed; no backup or service restart needed.',flush=True)
                return
            stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
            snapshot=BACKUPS/('cicd-'+stamp+'-'+uuid.uuid4().hex[:8]);snapshot.mkdir(mode=0o700,parents=True)
            (snapshot/'files').mkdir(mode=0o700)
            if STATE.exists():shutil.copy2(STATE,snapshot/'state.json')
            shutil.copy2(ROOT/'.env',snapshot/'production.env');os.chmod(snapshot/'production.env',0o600)
            shutil.copy2('/etc/reviseme/gunicorn.conf.py',snapshot/'gunicorn.conf.py');os.chmod(snapshot/'gunicorn.conf.py',0o600)
            for name in changed:
                target=check_local_path(ROOT,name)
                if target.exists():
                    dest=snapshot/'files'/name;dest.parent.mkdir(mode=0o700,parents=True,exist_ok=True);shutil.copy2(target,dest)
            (snapshot/'changes.json').write_text(json.dumps({'changed':changed,'previous':previous,'proposed':proposed},sort_keys=True))
            os.chmod(snapshot/'changes.json',0o600)
            stopped=True;stop_services()
            backup=verify_backup(run(['/usr/bin/python3',str(BACKUP_TOOL)],timeout=600))
            if changed:
                validate_plan(previous,proposed,ROOT)
                applied=True;apply_files(ROOT,stage,changed,proposed)
            run(['systemctl','start',*SERVICES],timeout=45);stopped=False
            wait_health()
            write_state(sha,proposed)
            print('PASS: ReviseMe deployed',sha[:12],'; backup',backup.name,'; code snapshot',snapshot.name,'; files changed',len(changed),flush=True)
        except Exception:
            if stopped or applied:
                try:
                    if not stopped:run(['systemctl','stop',*SERVICES],timeout=45)
                    if applied:
                        restore_files(ROOT,snapshot/'files',changed,proposed)
                    run(['systemctl','start',*SERVICES],timeout=45)
                    wait_health()
                    print('Rollback: prior ReviseMe code restored; database and uploads untouched.',flush=True)
                except Exception:print('BLOCKED: automatic rollback needs administrator attention.',flush=True)
            raise
        finally:
            shutil.rmtree(stage,ignore_errors=True)

if __name__=='__main__':
    try:main()
    except Exception as exc:
        print('BLOCKED:',str(exc),file=sys.stderr,flush=True)
        sys.exit(1)
