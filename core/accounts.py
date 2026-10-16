"""Local accounts; each account owns a separate progress database."""
import re, secrets, sqlite3
from pathlib import Path
from flask import Blueprint, current_app, request, session, render_template, redirect, url_for, abort
from werkzeug.security import generate_password_hash, check_password_hash
accounts=Blueprint('accounts',__name__)
def user_store():
    db=sqlite3.connect(current_app.config['PROGRESS_DB'])
    db.row_factory=sqlite3.Row
    db.execute('CREATE TABLE IF NOT EXISTS learners (id TEXT PRIMARY KEY, username TEXT UNIQUE COLLATE NOCASE, password TEXT NOT NULL)')
    return db
def learner():
    if not session.get('learner_id'): return None
    db=user_store()
    try: row=db.execute('SELECT id,username FROM learners WHERE id=?',(session['learner_id'],)).fetchone()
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
        username=request.form.get('username','').strip();password=request.form.get('password','')
        if not re.fullmatch(r'[A-Za-z0-9_-]{3,40}',username) or not 12<=len(password)<=200:
            error='Use a 3–40 character username (letters, numbers, _ or -) and a password of 12–200 characters.'
        elif action not in ('register','login'):abort(400)
        else:
            db=user_store()
            try:
                if action=='register':
                    uid=secrets.token_hex(16)
                    try:
                        with db:db.execute('INSERT INTO learners VALUES (?,?,?)',(uid,username,generate_password_hash(password)))
                    except sqlite3.IntegrityError:error='That username is already in use.'
                else:
                    row=db.execute('SELECT * FROM learners WHERE username=?',(username,)).fetchone()
                    if row and check_password_hash(row['password'],password):uid=row['id']
                    else:error='Username or password not recognised.'
                if not error:
                    session.clear();session['learner_id']=uid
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
