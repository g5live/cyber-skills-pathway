"""Private staging WSGI entry point. The local script remains the development entry."""
from importlib import import_module
import os
from pathlib import Path

from flask import abort, redirect, request, url_for


def _settings():
    secret = os.environ.get('SECRET_KEY', '')
    raw_database = os.environ.get('PROGRESS_DB', '')
    database = Path(raw_database)
    hosts = [host.strip() for host in os.environ.get('PATHWAY_TRUSTED_HOSTS', '').split(',') if host.strip()]
    if len(secret) < 32 or not raw_database or not database.is_absolute() or not database.parent.is_dir() or not hosts:
        raise RuntimeError('Set a strong SECRET_KEY, an absolute persistent PROGRESS_DB, and PATHWAY_TRUSTED_HOSTS.')
    return hosts


trusted_hosts = _settings()
app = import_module('cyber-skills-path').app
app.config.update(
    DEBUG=False,
    SESSION_COOKIE_SECURE=True,
    TRUSTED_HOSTS=trusted_hosts,
    ALLOW_LEARNER_REGISTRATION=False,
    MAX_CONTENT_LENGTH=64 * 1024,
)


@app.get('/healthz')
def health():
    return {'status': 'ok'}


@app.before_request
def private_staging():
    from core.accounts import learner

    if request.endpoint in (None, 'static', 'health', 'accounts.account', 'accounts.logout'):
        return None
    if request.blueprint == 'tutor':
        abort(404)
    if learner() is None:
        return redirect(url_for('accounts.account'))
    return None
