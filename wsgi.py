"""Generic WSGI entry point. Configure the hosting server to load `wsgi:application`."""
from flask import Blueprint, jsonify
from sqlalchemy import text

from app import app, db

health = Blueprint('health', __name__)


@health.get('/health/live')
def live():
    return jsonify({'status': 'live'}), 200


@health.get('/health/ready')
def ready():
    try:
        db.session.execute(text('SELECT 1'))
    except Exception:
        db.session.rollback()
        return jsonify({'status': 'not_ready'}), 503
    return jsonify({'status': 'ready'}), 200


app.register_blueprint(health)
application = app
