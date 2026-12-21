import os

bind = ["127.0.0.1:8081", "172.19.0.1:8081"]
workers = 1
threads = 4
timeout = 120
# Keep upstream connections open longer than the proxy idle timeout.
keepalive = 130
accesslog = "/var/log/reviseme/access.log"
# Paths, queries, referrers and user agents can contain credentials.
access_log_format = '%(h)s %(m)s %(s)s %(b)s %(D)s'
errorlog = "/var/log/reviseme/error.log"
loglevel = "info"

class LegacyStaticImageGuard:
    def __init__(self, app, blocked_paths):
        self.app = app
        self.blocked_paths = blocked_paths

    def __call__(self, environ, start_response):
        path = environ.get("PATH_INFO", "")
        if path in self.blocked_paths:
            body = b"Not Found"
            start_response("404 Not Found", [
                ("Content-Type", "text/plain; charset=utf-8"),
                ("Content-Length", str(len(body))),
                ("X-Content-Type-Options", "nosniff"),
                ("X-Frame-Options", "DENY"),
                ("Cache-Control", "no-store"),
            ])
            return [body]

        def secured_start(status, headers, exc_info=None):
            if environ.get("wsgi.url_scheme") != "https":
                headers = [(key, value) for key, value in headers
                           if key.lower() != "strict-transport-security"]
            return start_response(status, headers, exc_info)
        return self.app(environ, secured_start)


def post_worker_init(worker):
    from app import app as flask_app, db, Question
    with flask_app.app_context():
        flask_app.config.update(
            REVISE_ENV="production",
            DEBUG=False,
            SESSION_COOKIE_SECURE=True,
            SESSION_COOKIE_HTTPONLY=True,
            SESSION_COOKIE_SAMESITE="Lax",
            REMEMBER_COOKIE_SECURE=True,
            REMEMBER_COOKIE_HTTPONLY=True,
        )
        values = db.session.query(Question.ImagePath, Question.PhotoPath).all()
        blocked = set()
        for image_path, photo_path in values:
            for stored in (image_path, photo_path):
                if stored and not stored.startswith("private/"):
                    blocked.add("/static/" + stored.lstrip("/"))
        db.session.remove()
    worker.wsgi = LegacyStaticImageGuard(worker.wsgi, blocked)
