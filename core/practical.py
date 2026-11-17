"""Evidence-pack exercises; objective fields and self-reviewed reasoning stay distinct."""
from functools import lru_cache
import json
from pathlib import Path

from core.learning import connect


@lru_cache(maxsize=1)
def exercises():
    return json.loads((Path(__file__).resolve().parents[1] / 'data' / 'practical.json').read_text())


def _schema(db):
    db.execute("""CREATE TABLE IF NOT EXISTS practical_evidence (
        concept TEXT PRIMARY KEY, submitted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        answers TEXT NOT NULL, matched INTEGER NOT NULL, total INTEGER NOT NULL,
        reasoning TEXT NOT NULL, assistance TEXT NOT NULL)""")


def result(database, concept):
    with connect(database) as db:
        _schema(db)
        entry = db.execute(
            'SELECT submitted_at, matched, total, reasoning, assistance FROM practical_evidence WHERE concept=?',
            (concept,),
        ).fetchone()
    return dict(zip(('submitted_at', 'matched', 'total', 'reasoning', 'assistance'), entry)) if entry else None


def record(database, concept, answers, reasoning, assistance):
    pack = exercises()[concept]
    tasks = pack['tasks']
    normalise = lambda value: ' '.join(value.casefold().split())
    if len(answers) != len(tasks) or not reasoning.strip() or len(reasoning) > 2000:
        return False
    if any(not value.strip() or len(value) > 500 for value in answers) or assistance not in ('unaided', 'notes', 'tutor'):
        return False
    matched = sum(normalise(value) in {normalise(expected) for expected in task['answers']}
                  for value, task in zip(answers, tasks))
    with connect(database) as db:
        _schema(db)
        changed = db.execute(
            'INSERT OR IGNORE INTO practical_evidence (concept, answers, matched, total, reasoning, assistance) VALUES (?, ?, ?, ?, ?, ?)',
            (concept, json.dumps(answers), matched, len(tasks), reasoning, assistance),
        ).rowcount
    return changed == 1
