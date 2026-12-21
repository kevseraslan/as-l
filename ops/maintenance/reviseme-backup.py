#!/usr/bin/env python3
"""Root-only local backup of ReviseMe PostgreSQL and private uploads."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tarfile

BACKUP_ROOT = Path('/root/backups/reviseme')
UPLOAD_ROOT = Path('/root/as-l/instance/private_uploads')
CONTAINER = 'reviseme-pg'
DATABASE = 'reviseme'


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    if os.geteuid() != 0:
        raise SystemExit('backup must run as root')
    BACKUP_ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(BACKUP_ROOT, 0o700)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    final = BACKUP_ROOT / f'automated-{stamp}'
    work = BACKUP_ROOT / f'.automated-{stamp}.partial'
    if final.exists() or work.exists():
        raise SystemExit('backup timestamp collision')
    work.mkdir(mode=0o700)
    try:
        dump = work / 'reviseme.dump'
        with dump.open('xb') as output:
            subprocess.run(
                ['docker', 'exec', CONTAINER, 'pg_dump', '-U', 'reviseme_cluster_admin',
                 '--format=custom', '--no-owner', '--dbname', DATABASE],
                stdout=output, stderr=subprocess.PIPE, check=True, timeout=600,
            )
            output.flush()
            os.fsync(output.fileno())
        os.chmod(dump, 0o600)

        uploads = work / 'private_uploads.tar.gz'
        with tarfile.open(uploads, 'w:gz') as archive:
            if UPLOAD_ROOT.exists():
                archive.add(UPLOAD_ROOT, arcname='private_uploads', recursive=True)
        os.chmod(uploads, 0o600)

        manifest = {
            'created_at_utc': datetime.now(timezone.utc).isoformat(),
            'database': DATABASE,
            'container': CONTAINER,
            'files': {
                dump.name: {'size_bytes': dump.stat().st_size, 'sha256': sha256(dump)},
                uploads.name: {'size_bytes': uploads.stat().st_size, 'sha256': sha256(uploads)},
            },
            'scope': 'PostgreSQL custom dump and private uploads; no env/secret files',
        }
        manifest_path = work / 'manifest.json'
        manifest_path.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
        os.chmod(manifest_path, 0o600)
        dump_size = dump.stat().st_size
        uploads_size = uploads.stat().st_size
        os.rename(work, final)
        print(f'ReviseMe backup complete: {final.name}; database_bytes={dump_size}; uploads_bytes={uploads_size}')
    except Exception:
        # Preserve partial evidence for diagnosis; never delete existing backups.
        print(f'ReviseMe backup failed; partial data preserved at {work.name}')
        raise


if __name__ == '__main__':
    main()
