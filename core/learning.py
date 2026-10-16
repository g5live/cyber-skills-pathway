"""Concept-led learning and local single-user progress, independent of exam claims."""
import json
from contextlib import contextmanager
import sqlite3
from pathlib import Path
from functools import lru_cache

STAGES = ('Learning', 'Observing', 'Practising', 'Reinforcing', 'Checking')
PATHWAYS = [
    ('ai', '✦', 'Utilising AI', False),
    ('foundations', '🧱', 'Foundational Skills', False),
    ('security', '🛡️', 'Security Basics', False),
    ('network', '🌐', 'Network Basics', False),
    ('practitioner', '🔎', 'Security Practitioner', True),
    ('junior', '🧭', 'Junior Pentester', True),
    ('registered', '📋', 'Registered Pentester', True),
    ('offensive', '⚔️', 'Offensive Security', True),
    ('redteam', '🎯', 'Red Team Ops', True),
    ('exploit', '🧬', 'Exploit Developer', True),
]


@lru_cache(maxsize=2)
def _read_lessons(path, modified, size):
    # Catalogue data is read-only; adaptation builds a separate dict.
    return json.loads(Path(path).read_text())

def lessons():
    path=Path(__file__).resolve().parents[1]/'data/learning.json'
    stat=path.stat()
    return _read_lessons(str(path),stat.st_mtime_ns,stat.st_size)


@contextmanager
def connect(database):
    db = sqlite3.connect(database)
    db.execute('CREATE TABLE IF NOT EXISTS progress (concept TEXT PRIMARY KEY, stage INTEGER NOT NULL)')
    db.execute('CREATE TABLE IF NOT EXISTS preferences (key TEXT PRIMARY KEY, value TEXT NOT NULL)')
    try:
        with db:
            yield db
    finally:
        db.close()


def progress(database):
    with connect(database) as db:
        return dict(db.execute('SELECT concept, stage FROM progress'))


def advance(database, concept, stage):
    with connect(database) as db:
        current = db.execute('SELECT stage FROM progress WHERE concept = ?', (concept,)).fetchone()
        completed = current[0] if current else 0
        if stage != completed + 1 or not 1 <= stage <= 5:
            return False
        db.execute('INSERT INTO progress VALUES (?, ?) ON CONFLICT(concept) DO UPDATE SET stage=excluded.stage', (concept, stage))
        return True


def preference(database, value=None):
    with connect(database) as db:
        if value is not None:
            db.execute("INSERT INTO preferences VALUES ('path', ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (value,))
        row = db.execute("SELECT value FROM preferences WHERE key='path'").fetchone()
        return row[0] if row else 'foundations'


def coverage(records, concepts):
    # Fixed published starter scope: unseen concepts remain in the denominator.
    return round(sum(records.get(item['id'], 0) for item in concepts) / (5 * len(concepts)) * 100) if concepts else 0


def cards(records):
    content = lessons()
    result = []
    for key, icon, title, planned in PATHWAYS:
        owned=[item for item in content if item['path']==key]
        lookup={item['id']:item for item in content}
        references={item['id'] for item in content if key in item['tiers']}
        pending=[dependency for item in owned for dependency in item.get('prerequisites',[])]
        visited=set()
        while pending:
            dependency=pending.pop()
            if dependency in visited:continue
            visited.add(dependency)
            if dependency in lookup:
                references.add(dependency)
                pending.extend(lookup[dependency].get('prerequisites',[]))
        mapped=[item for item in content if item['id'] in references]
        result.append(dict(key=key, icon=icon, title=title, planned=planned,
                           percent=coverage(records,owned),count=len(owned),own_count=len(owned),
                           shared_count=sum(item['path']!=key for item in mapped),
                           mapped_percent=coverage(records,mapped)))
    return result


def matches_answer(item, stage, answer):
    key = {3: 'answer', 4: 'reinforce_answer', 5: 'checkpoint_answer'}[stage]
    candidate = ' '.join(answer.strip().split())
    expected = ' '.join(item[key].strip().split())
    if not item.get('case_sensitive', False):
        candidate, expected = candidate.casefold(), expected.casefold()
    alternatives = item.get(key + '_alternatives', [])
    return candidate == expected or any(candidate == (' '.join(value.split()) if item.get('case_sensitive') else ' '.join(value.split()).casefold()) for value in alternatives)


def record_attempt(database, concept, stage, answer, correct, confidence='unsure', assistance='unrecorded', reflection=''):
    with connect(database) as db:
        db.execute('CREATE TABLE IF NOT EXISTS attempts (id INTEGER PRIMARY KEY, concept TEXT NOT NULL, stage INTEGER NOT NULL, answer TEXT NOT NULL, correct INTEGER NOT NULL, confidence TEXT NOT NULL, assistance TEXT NOT NULL, reflection TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)')
        db.execute('INSERT INTO attempts (concept,stage,answer,correct,confidence,assistance,reflection) VALUES (?,?,?,?,?,?,?)',(concept,stage,answer[:500],int(correct),confidence,assistance,reflection[:2000]))

def recent_attempts(database):
    with connect(database) as db:
        exists=db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='attempts'").fetchone()
        if not exists:return []
        db.row_factory=sqlite3.Row
        return [dict(row) for row in db.execute('SELECT concept,stage,correct,confidence,assistance,reflection,created_at FROM attempts ORDER BY id DESC LIMIT 10')]
