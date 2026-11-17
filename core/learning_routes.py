import hmac
import secrets
import json
from pathlib import Path
from core import practical, recall
from flask import Blueprint, current_app, render_template, request, redirect, url_for, session, abort, flash
from core.learning import lessons, progress, advance, cards, preference, coverage, STAGES, matches_answer, PATHWAYS, record_attempt, recent_attempts

learning = Blueprint('learning', __name__)
PATHS = ('foundations', 'security', 'network', 'ai')
from core.experience import LEVELS, THEMES, setting, recommend, adapted, experience, study_routes
from core.accounts import learner


def database():
    from core.accounts import progress_database
    return progress_database()


def csrf():
    if 'learning_csrf' not in session:
        session['learning_csrf'] = secrets.token_hex(24)
    return session['learning_csrf']


@learning.before_request
def protect_forms():
    csrf()
    if request.method == 'POST' and not hmac.compare_digest(request.form.get('csrf', ''), csrf()):
        abort(400, 'Invalid form token. Reload the page and try again.')


@learning.context_processor
def template_helpers():
    return {'experience': experience(database()), 'experience_mode': setting(database(),'level'), 'theme': setting(database(), 'theme'), 'levels': LEVELS, 'learner': learner(), 'csrf_token': csrf, 'stages': STAGES, 'pathway_names': {key: icon + ' ' + title for key, icon, title, _ in PATHWAYS}}


@learning.route('/')
def dashboard():
    records = progress(database())
    selected = preference(database())
    content = sorted(lessons(), key=lambda item: item['path'] != selected)
    return render_template('dashboard.html', cards=cards(records), lessons=content, records=records,
                           selected=selected, recommendations=recommend(records,selected,focus=setting(database(),'study_focus')), study_focus=study_routes().get(setting(database(),'study_focus')))


@learning.route('/orientation', methods=['GET', 'POST'])
def orientation():
    if request.method == 'POST':
        path = request.form.get('path')
        if path not in PATHS:
            abort(400)
        level=request.form.get('level','auto')
        if level not in (*LEVELS,'auto'):abort(400)
        setting(database(),'level',level)
        preference(database(), path)
        return redirect(url_for('learning.dashboard'))
    return render_template('orientation.html')


@learning.route('/placement', methods=['GET', 'POST'])
def placement():
    selected = request.values.get('path', 'foundations')
    if selected not in PATHS:
        abort(400)
    # A small sample informs entry advice, never progress or certification scores.
    sample = [item for item in lessons() if item['id'] in ('linux-navigation', 'python-data', 'permissions', 'integrity', 'dns', 'subnets') and item['path'] in ('foundations', selected)]
    recommendation = None
    if request.method == 'POST':
        correct = sum(matches_answer(item, 3, request.form.get(item['id'], '')) for item in sample)
        recommendation = selected if correct >= len(sample) - 1 else 'foundations'
        if selected == 'foundations' and correct == len(sample):
            recommendation = 'security'
        gaps = [item['title'] for item in sample if not matches_answer(item, 3, request.form.get(item['id'], ''))]
        return render_template('placement.html', sample=sample, selected=selected, recommendation=recommendation,
                               correct=correct, gaps=gaps)
    return render_template('placement.html', sample=sample, selected=selected, recommendation=None)


@learning.route('/learn/<concept>', methods=['GET', 'POST'])
def lesson(concept):
    item = next((item for item in lessons() if item['id'] == concept), None)
    if item is not None: item = adapted(item, experience(database()))
    if item is None:
        abort(404)
    completed = progress(database()).get(concept, 0)
    stage = min(completed + 1, 5)
    message = None
    if request.method == 'POST':
        if request.form.get('stage') != str(stage) or completed == 5:
            abort(400, 'This stage has already changed. Reload the lesson.')
        answer_key = {3: 'answer', 4: 'reinforce_answer', 5: 'checkpoint_answer'}.get(stage)
        answer=request.form.get('answer','')
        correct=not answer_key or matches_answer(item,stage,answer)
        if answer_key:
            if len(answer)>500:abort(400)
            confidence=request.form.get('confidence','unsure')
            assistance=request.form.get('assistance','unrecorded')
            if confidence not in ('guess','unsure','confident') or assistance not in ('unrecorded','unaided','notes','tutor'):abort(400)
            record_attempt(database(),concept,stage,answer,correct,confidence,assistance,request.form.get('reflection',''))
        if answer_key and not correct:
            message = 'Not quite. '+item.get('misconception','Review the lesson notes below and trace the example before trying again.')
        elif advance(database(), concept, stage):
            if stage == 5:
                recall.schedule(database(), concept)
            if answer_key:
                prefix = {3: 'practice', 4: 'reinforce', 5: 'checkpoint'}[stage]
                flash(item[prefix + '_feedback'], 'learning')
            return redirect(url_for('learning.lesson', concept=concept))
    content = lessons()
    related = [entry for entry in content if entry['id'] in item.get('prerequisites', [])]
    sequence = [entry for entry in content if entry['path'] == item['path']]
    index = next(i for i, entry in enumerate(sequence) if entry['id'] == concept)
    next_lesson = sequence[index + 1] if index + 1 < len(sequence) else None
    return render_template('learning_lesson.html', lesson=item, stage=stage, completed=completed,
                           message=message, related=related, next_lesson=next_lesson,
                           practical_available=concept in practical.exercises())


@learning.route('/coverage/<exam>')
def exam_coverage(exam):
    if exam not in ('security_plus', 'ccna'):
        abort(404)
    index = json.loads((Path(__file__).resolve().parents[1] / 'data' / 'exam-objectives.json').read_text())
    blueprint = index[exam]
    lookup = {item['id']: item for item in lessons()}
    content = [dict(lookup[row['lesson']], objective=row['id']) for row in blueprint['objectives']]
    records = progress(database())
    return render_template('coverage.html', exam=blueprint['title'], source=blueprint['source'],
                           lessons=content, records=records, percent=coverage(records, content))


@learning.get('/recall')
def recall_queue():
    db = database()
    recall.sync_schedules(db)
    titles = {item['id']: item['title'] for item in lessons()}
    return render_template('recall.html', evidence=recall.entries(db), titles=titles)


@learning.route('/recall/<concept>', methods=['GET', 'POST'])
def recall_lesson(concept):
    item = recall.questions().get(concept)
    if item is None:
        abort(404)
    db = database()
    if request.method == 'POST':
        if request.form.get('version') != str(item['version']) or not recall.submit(
            db, concept, item['version'], request.form.get('answer', ''),
            request.form.get('confidence', ''), request.form.get('assistance', ''),
        ):
            abort(400, 'The revisit is not due, has already been recorded, or the form is incomplete.')
        return redirect(url_for('learning.recall_lesson', concept=concept))
    entry = next((record for record in recall.entries(db) if record['concept'] == concept), None)
    if entry is None:
        abort(404)
    title = next(lesson['title'] for lesson in lessons() if lesson['id'] == concept)
    return render_template('recall.html', item=item, entry=entry, title=title)


@learning.route('/practical/<concept>', methods=['GET', 'POST'])
def practical_lesson(concept):
    pack = practical.exercises().get(concept)
    if pack is None:
        abort(404)
    db = database()
    if request.method == 'POST':
        answers = [request.form.get(f'part-{i}', '') for i in range(len(pack['tasks']))]
        if not practical.record(db, concept, answers, request.form.get('reasoning', ''),
                                request.form.get('assistance', '')):
            abort(400, 'Complete every field. An earlier first attempt cannot be replaced.')
        return redirect(url_for('learning.practical_lesson', concept=concept))
    return render_template('practical.html', pack=pack, result=practical.result(db, concept), concept=concept)


@learning.route('/pathway/<path>')
def pathway(path):
    card = next((item for item in cards(progress(database())) if item['key'] == path), None)
    if card is None:
        abort(404)
    content = [item for item in lessons() if item['path'] == path]
    return render_template('pathway.html', card=card, lessons=content, records=progress(database()))


@learning.route('/preferences',methods=['GET','POST'])
def preferences():
    if request.method=='POST':
        level=request.form.get('level');theme=request.form.get('theme')
        if level not in (*LEVELS, 'auto') or theme not in THEMES:abort(400)
        setting(database(),'level',level);setting(database(),'theme',theme)
        return redirect(url_for('learning.dashboard'))
    return render_template('preferences.html')


@learning.route('/study',methods=['GET','POST'])
def study():
    routes=study_routes()
    if request.method=='POST':
        focus=request.form.get('focus','')
        if focus and focus not in routes:abort(400)
        setting(database(),'study_focus',focus)
        return redirect(url_for('learning.dashboard'))
    content={item['id']:item for item in lessons()}
    return render_template('study.html',routes=routes,content=content,records=progress(database()),focus=setting(database(),'study_focus'),attempts=recent_attempts(database()), practical_packs=practical.exercises())
