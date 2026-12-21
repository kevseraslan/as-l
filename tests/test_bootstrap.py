"""Fail-closed test DB bootstrap. Import before importing the Flask application."""
import os
import tempfile
import ipaddress
import socket

# Test processes may talk to the local browser server only. Block outbound DNS
# and socket connections even if provider credentials are present in the environment.
os.environ['PYTHON_DOTENV_DISABLED'] = '1'
_getaddrinfo = socket.getaddrinfo
_connect = socket.socket.connect
_connect_ex = socket.socket.connect_ex


def _local_host(host):
    if isinstance(host, bytes):
        host = host.decode('ascii', errors='ignore')
    if host in ('localhost', None):
        return True
    try:
        return ipaddress.ip_address(host.split('%', 1)[0]).is_loopback
    except (ValueError, AttributeError):
        return False


def _guarded_getaddrinfo(host, *args, **kwargs):
    if not _local_host(host):
        raise RuntimeError('External network access is disabled in tests')
    return _getaddrinfo(host, *args, **kwargs)


def _guarded_connect(sock, address):
    if isinstance(address, tuple) and not _local_host(address[0]):
        raise RuntimeError('External network access is disabled in tests')
    return _connect(sock, address)


def _guarded_connect_ex(sock, address):
    if isinstance(address, tuple) and not _local_host(address[0]):
        raise RuntimeError('External network access is disabled in tests')
    return _connect_ex(sock, address)


socket.getaddrinfo = _guarded_getaddrinfo
socket.socket.connect = _guarded_connect
socket.socket.connect_ex = _guarded_connect_ex
os.environ.pop('GEMINI_API_KEY', None)
os.environ.pop('OPENAI_API_KEY', None)
os.environ.pop('DEEPSEEK_API_KEY', None)
os.environ.pop('OPENROUTER_API_KEY', None)

_ROOT = tempfile.mkdtemp(prefix='reviseme-safe-tests-')
os.environ['REVISE_ENV'] = 'test'
os.environ['REVISE_TEST_ALLOW_MOCK_AI'] = '1'
configured_test_uri = os.environ.get('REVISE_TEST_DATABASE_URI')
production_uri = os.environ.get('REVISE_DATABASE_URI') or os.environ.get('DATABASE_URL')
if configured_test_uri and production_uri and configured_test_uri == production_uri:
    raise RuntimeError('Test database URI must not equal the production URI.')
if configured_test_uri:
    from sqlalchemy.engine import make_url
    parsed_test_uri = make_url(configured_test_uri)
    if not parsed_test_uri.drivername.startswith('sqlite') and parsed_test_uri.host not in {'localhost', '127.0.0.1', '::1'}:
        raise RuntimeError('Test databases must be local and isolated.')
else:
    configured_test_uri = 'sqlite:///' + os.path.join(_ROOT, 'test.db').replace('\\', '/')
os.environ['REVISE_TEST_DATABASE_URI'] = configured_test_uri
os.environ.pop('REVISE_DATABASE_URI', None)
os.environ.pop('DATABASE_URL', None)
os.environ.pop('REVISE_TEST_SQLSERVER_ACK', None)
os.environ['SECRET_KEY'] = 'temporary-test-only-secret'
os.environ['REVISE_CORS_ORIGINS'] = 'http://127.0.0.1:5018'



def login_id(uid):
    """Use the same password-bound identity as production for synthetic sessions."""
    import app as application
    with application.app.app_context():
        return application.db.session.get(application.User, uid).get_id()
