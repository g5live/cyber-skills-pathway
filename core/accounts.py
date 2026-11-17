"""Local accounts; each account owns a separate progress database."""
import re, secrets, sqlite3
from contextlib import closing
from pathlib import Path
from flask import Blueprint, current_app, request, session, render_template, redirect, url_for, abort
from werkzeug.security import generate_password_hash, check_password_hash
accounts=Blueprint('accounts',__name__)
def user_store():
    db=sqlite3.connect(current_app.config['PROGRESS_DB'])
    db.row_factory=sqlite3.Row
    db.execute('CREATE TABLE IF NOT EXISTS learners (id TEXT PRIMARY KEY, username TEXT UNIQUE COLLATE NOCASE, password TEXT NOT NULL, auth_version INTEGER NOT NULL DEFAULT 0)')
    if 'auth_version' not in {row[1] for row in db.execute('PRAGMA table_info(learners)')}:
        with db:
            db.execute('BEGIN IMMEDIATE')
            if 'auth_version' not in {row[1] for row in db.execute('PRAGMA table_info(learners)')}:
                db.execute('ALTER TABLE learners ADD COLUMN auth_version INTEGER NOT NULL DEFAULT 0')
    return db
def learner():
    if not session.get('learner_id'): return None
    db=user_store()
    try: row=db.execute('SELECT id,username FROM learners WHERE id=? AND auth_version=?',(session['learner_id'],session.get('learner_auth',0))).fetchone()
    finally: db.close()
    return dict(row) if row else None
def progress_database():
    user=learner()
    base=Path(current_app.config['PROGRESS_DB'])
    if not user:return str(base)
    directory=base.parent/(base.stem+'-learners');directory.mkdir(exist_ok=True)
    return str(directory/(user['id']+'.sqlite3'))
@accounts.route('/account',methods=['GET','POST'])
def account():
    from core.learning_routes import csrf
    error=None
    if request.method=='POST':
        import hmac
        if not hmac.compare_digest(request.form.get('csrf',''),csrf()):abort(400)
        action=request.form.get('action')
        if action=='register' and not current_app.config.get('ALLOW_LEARNER_REGISTRATION', True):abort(403)
        username=request.form.get('username','').strip();password=request.form.get('password','')
        if not re.fullmatch(r'[A-Za-z0-9_-]{3,40}',username) or not 12<=len(password)<=200:
            error='Use a 3–40 character username (letters, numbers, _ or -) and a password of 12–200 characters.'
        elif action not in ('register','login'):abort(400)
        else:
            db=user_store()
            try:
                auth_version=0
                if action=='register':
                    uid=secrets.token_hex(16)
                    try:
                        with db:db.execute('INSERT INTO learners (id,username,password) VALUES (?,?,?)',(uid,username,generate_password_hash(password)))
                    except sqlite3.IntegrityError:error='That username is already in use.'
                else:
                    row=db.execute('SELECT * FROM learners WHERE username=?',(username,)).fetchone()
                    if row and check_password_hash(row['password'],password):
                        uid=row['id'];auth_version=row['auth_version']
                    else:error='Username or password not recognised.'
                if not error:
                    session.clear();session['learner_id']=uid;session['learner_auth']=auth_version
                    return redirect(url_for('learning.dashboard'))
            finally:db.close()
    return render_template('account.html',error=error)
@accounts.route('/logout',methods=['POST'])
def logout():
    from core.learning_routes import csrf
    import hmac
    if not hmac.compare_digest(request.form.get('csrf',''),csrf()):abort(400)
    session.clear()
    return redirect(url_for('learning.dashboard'))

@accounts.get('/account/export')
def export_progress():
    """Export only the signed-in learner’s progress and submitted evidence."""
    from flask import jsonify

    user = learner()
    if user is None:
        abort(401)
    data = {'schema_version': 1, 'username': user['username'], 'records': {}}
    with closing(sqlite3.connect(progress_database())) as db:
        db.row_factory = sqlite3.Row
        existing = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for table in ('progress', 'preferences', 'attempts', 'delayed_recall', 'practical_evidence'):
            data['records'][table] = [dict(row) for row in db.execute(f'SELECT * FROM {table}')] if table in existing else []
    response = jsonify(data)
    response.headers['Content-Disposition'] = 'attachment; filename=pathway-progress.json'
    response.headers['Cache-Control'] = 'no-store'
    return response


def register_account_commands(app):
    """Private operator commands: identity must be confirmed outside the tool."""
    import click

    def validate(username, password):
        if not re.fullmatch(r'[A-Za-z0-9_-]{3,40}', username) or not 12 <= len(password) <= 200:
            raise click.ClickException('Use a valid username and a password of 12–200 characters.')

    @app.cli.command('create-learner')
    @click.argument('username')
    @click.password_option()
    def create_learner(username, password):
        validate(username, password)
        db = user_store()
        try:
            with db:
                db.execute('INSERT INTO learners (id,username,password) VALUES (?,?,?)',
                           (secrets.token_hex(16), username, generate_password_hash(password)))
        except sqlite3.IntegrityError as error:
            raise click.ClickException('Username is already in use.') from error
        finally:
            db.close()
        click.echo('Learner created.')

    @app.cli.command('recover-learner')
    @click.argument('username')
    @click.password_option()
    def recover_learner(username, password):
        validate(username, password)
        db = user_store()
        try:
            with db:
                changed = db.execute(
                    'UPDATE learners SET password=?, auth_version=auth_version+1 WHERE username=?',
                    (generate_password_hash(password), username),
                ).rowcount
            if changed != 1:
                raise click.ClickException('Learner not found.')
        finally:
            db.close()
        click.echo('Password changed; old sessions revoked. Progress retained.')
