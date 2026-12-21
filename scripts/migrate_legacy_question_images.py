"""Copy-only migration of legacy public question images to private storage.

The default mode is a dry run. Applying requires a disposable SQLite database
copy, an explicit acknowledgement, and an external verified backup path. Public
source images are never deleted by this tool. SQL Server/production execution is
intentionally unsupported pending a reviewed staging migration.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import uuid

from PIL import Image


def _inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _source_path(stored: str, public_root: Path) -> Path:
    normalized = stored.replace('\\', '/').lstrip('/')
    if normalized.startswith('static/'):
        normalized = normalized[len('static/'):]
    candidate = (public_root / normalized).resolve()
    if not _inside(candidate, public_root):
        raise ValueError('legacy path escapes the declared public root')
    return candidate


def _image_bytes_as_jpeg(source: Path) -> bytes:
    with Image.open(source) as image:
        image.verify()
    with Image.open(source) as image:
        from io import BytesIO
        out = BytesIO()
        image.convert('RGB').save(out, format='JPEG', quality=88, optimize=True)
        return out.getvalue()


def migrate(db_path: Path, public_root: Path, private_root: Path, backup_path: Path | None,
            *, apply: bool = False, acknowledge_copy: bool = False) -> dict:
    db_path = db_path.resolve()
    public_root = public_root.resolve()
    private_root = private_root.resolve()
    repo_live_db = (Path(__file__).resolve().parents[1] / 'instance' / 'revise.db').resolve()
    if db_path == repo_live_db:
        raise ValueError('refusing the repository database; use a disposable copy')
    if not db_path.is_file() or not public_root.is_dir():
        raise ValueError('database copy and public image root must exist')
    if _inside(private_root, public_root):
        raise ValueError('private destination must be outside the public/static root')
    if apply and not acknowledge_copy:
        raise ValueError('apply requires explicit disposable-copy acknowledgement')
    if apply and (backup_path is None or backup_path.resolve() == db_path):
        raise ValueError('apply requires a separate backup path')

    connection = sqlite3.connect(str(db_path))
    connection.row_factory = sqlite3.Row
    try:
        if connection.execute('PRAGMA quick_check').fetchone()[0] != 'ok':
            raise ValueError('SQLite integrity check failed')
        tables = {r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if 'Questions' not in tables:
            raise ValueError('Questions table not found')
        columns = {row['name'] for row in connection.execute('PRAGMA table_info(Questions)')}
        required = {'QuestionId', 'UserId'}
        if not required.issubset(columns):
            raise ValueError('Questions schema is missing required owner/id columns')
        path_column = next((name for name in ('ImagePath', 'PhotoPath') if name in columns), None)
        if not path_column:
            raise ValueError('Questions has no image path column')
        rows = connection.execute(
            f'SELECT QuestionId, UserId, "{path_column}" AS image_path FROM Questions '
            f'WHERE "{path_column}" IS NOT NULL AND trim("{path_column}") <> ? ORDER BY QuestionId',
            ('',),
        ).fetchall()
        candidates = []
        for row in rows:
            stored = str(row['image_path'])
            if stored.startswith('private/'):
                continue
            source = _source_path(stored, public_root)
            if not source.is_file():
                candidates.append({'question_id': row['QuestionId'], 'status': 'MISSING_SOURCE',
                                   'source': stored})
                continue
            try:
                jpeg = _image_bytes_as_jpeg(source)
            except Exception as exc:
                candidates.append({'question_id': row['QuestionId'], 'status': 'UNREADABLE_IMAGE',
                                   'source': stored, 'reason': type(exc).__name__})
                continue
            candidates.append({'question_id': row['QuestionId'], 'user_id': row['UserId'],
                               'source': stored, 'source_path': source,
                               'jpeg': jpeg, 'sha256': hashlib.sha256(jpeg).hexdigest(),
                               'status': 'READY'})

        report_rows = [{k: v for k, v in row.items() if k not in {'source_path', 'jpeg'}}
                       for row in candidates]
        if not apply:
            return {'mode': 'DRY_RUN', 'database': str(db_path), 'path_column': path_column,
                    'ready': sum(r['status'] == 'READY' for r in candidates),
                    'issues': sum(r['status'] != 'READY' for r in candidates), 'items': report_rows}
        if any(row['status'] != 'READY' for row in candidates):
            raise ValueError('apply refused because the dry-run set contains unresolved files')

        backup_path = backup_path.resolve()
        backup_path.parent.mkdir(parents=True, exist_ok=True)
        if backup_path.exists():
            raise ValueError('backup destination already exists; choose a new path')
        backup = sqlite3.connect(str(backup_path))
        try:
            connection.backup(backup)
        finally:
            backup.close()
        verify_backup = sqlite3.connect(str(backup_path))
        try:
            if verify_backup.execute('PRAGMA quick_check').fetchone()[0] != 'ok':
                raise ValueError('backup integrity check failed')
        finally:
            verify_backup.close()

        created_files = []
        try:
            connection.execute('BEGIN IMMEDIATE')
            manifest = []
            for row in candidates:
                filename = f'{uuid.uuid4().hex}.jpg'
                target_dir = private_root / str(row['user_id'])
                target_dir.mkdir(parents=True, exist_ok=True)
                target = target_dir / filename
                with target.open('xb') as handle:
                    handle.write(row['jpeg'])
                created_files.append(target)
                new_value = f'private/{filename}'
                updated = connection.execute(
                    f'UPDATE Questions SET "{path_column}"=? WHERE QuestionId=? AND UserId=? AND "{path_column}"=?',
                    (new_value, row['question_id'], row['user_id'], row['source']),
                ).rowcount
                if updated != 1:
                    raise RuntimeError('database row changed during migration')
                manifest.append({'question_id': row['question_id'], 'user_id': row['user_id'],
                                 'old_path': row['source'], 'new_path': new_value,
                                 'sha256': row['sha256']})
            connection.commit()
            return {'mode': 'APPLIED_TO_DISPOSABLE_COPY', 'database': str(db_path),
                    'backup': str(backup_path), 'path_column': path_column,
                    'migrated': len(manifest), 'items': manifest}
        except Exception:
            connection.rollback()
            for target in created_files:
                try:
                    target.unlink()
                except OSError:
                    pass
            raise
    finally:
        connection.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database-copy', type=Path, required=True)
    parser.add_argument('--public-root', type=Path, required=True)
    parser.add_argument('--private-root', type=Path, required=True)
    parser.add_argument('--backup', type=Path)
    parser.add_argument('--apply', action='store_true', help='apply only to an explicitly acknowledged disposable SQLite copy')
    parser.add_argument('--acknowledge-disposable-copy', action='store_true')
    args = parser.parse_args()
    try:
        result = migrate(args.database_copy, args.public_root, args.private_root, args.backup,
                         apply=args.apply, acknowledge_copy=args.acknowledge_disposable_copy)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({'error': str(exc), 'error_type': type(exc).__name__}), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
