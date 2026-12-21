"""Resend transactional email: bounded requests and a persistent local quota."""
import fcntl
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import requests


class DeliveryError(Exception):
    pass


class AmbiguousDelivery(DeliveryError):
    """The provider may have accepted the request; never retry automatically."""
    pass


def _reserve_quota(path, now=None):
    """Reserve before sending; failures consume a slot to fail safely on ambiguity.

    Shared by local workers via flock. This is a conservative application guard,
    not a substitute for provider account-wide quota enforcement.
    """
    now = now or datetime.now(timezone.utc)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    lock_fd = os.open(str(path) + '.lock', os.O_CREAT | os.O_RDWR, 0o600)
    with os.fdopen(lock_fd, 'r+', encoding='utf-8') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            if path.exists():
                content = path.read_text(encoding='utf-8')
                state = json.loads(content)
            else:
                state = {}
            if not isinstance(state, dict):
                raise ValueError('invalid quota state')
            day, month = now.strftime('%Y-%m-%d'), now.strftime('%Y-%m')
            daily = int(state.get('daily', 0)) if state.get('day') == day else 0
            monthly = int(state.get('monthly', 0)) if state.get('month') == month else 0
            last = float(state.get('last', 0))
            if min(daily, monthly, last) < 0:
                raise ValueError('invalid quota state')
        except (ValueError, TypeError, OSError) as exc:
            raise DeliveryError('quota state unavailable') from exc
        if daily >= 90 or monthly >= 2700 or now.timestamp() - last < 1:
            raise DeliveryError('local sending limit reached')
        state = {'day': day, 'daily': daily + 1, 'month': month,
                 'monthly': monthly + 1, 'last': now.timestamp()}
        fd, tmp = tempfile.mkstemp(prefix='.resend-quota-', dir=path.parent)
        try:
            os.fchmod(fd, 0o600)
            with os.fdopen(fd, 'w', encoding='utf-8') as stream:
                json.dump(state, stream)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(tmp, path)
            directory = os.open(path.parent, os.O_DIRECTORY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)



def send_password_reset(*, api_key, recipient, body, idempotency_key, quota_path):
    if not api_key:
        raise DeliveryError('email provider not configured')
    _reserve_quota(quota_path)
    try:
        response = requests.post(
            'https://api.resend.com/emails',
            headers={'Authorization': 'Bearer ' + api_key,
                     'Idempotency-Key': 'reset/' + idempotency_key},
            json={'from': 'ReviseMe <noreply@revisemee.com>', 'to': [recipient],
                  'subject': 'Şifre Sıfırlama', 'text': body},
            timeout=(3.05, 10), allow_redirects=False,
        )
    except requests.RequestException:
        raise AmbiguousDelivery('email provider outcome unknown') from None
    if response.status_code >= 500 or response.status_code in (408, 409):
        raise AmbiguousDelivery('email provider outcome unknown')
    if response.status_code not in (200, 201):
        raise DeliveryError('email provider rejected request')
