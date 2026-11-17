"""Versioned, first-attempt delayed recall. Never updates lesson completion."""
from datetime import datetime, timedelta, timezone
from functools import lru_cache
import json
from pathlib import Path
import sqlite3

from core.learning import connect

DELAY = timedelta(hours=48)
CONFIDENCE = {'guess', 'unsure', 'confident'}
ASSISTANCE = {'unaided', 'notes', 'tutor'}


@lru_cache(maxsize=1)
def questions():
    return json.loads((Path(__file__).resolve().parents[1] / 'data' / 'recall.json').read_text())


def _schema(db):
    db.execute("""
        CREATE TABLE IF NOT EXISTS delayed_recall (
            concept TEXT NOT NULL, version INTEGER NOT NULL, due_at TEXT NOT NULL,
            submitted_at TEXT, answer TEXT, correct INTEGER, confidence TEXT, assistance TEXT,
            PRIMARY KEY (concept, version)
        )
    """)


def _timestamp(value):
    return value.astimezone(timezone.utc).isoformat(timespec='seconds')


def schedule(database, concept, *, now=None):
    item = questions().get(concept)
    if item is None:
        return
    due = _timestamp((now or datetime.now(timezone.utc)) + DELAY)
    with connect(database) as db:
        _schema(db)
        db.execute('INSERT OR IGNORE INTO delayed_recall (concept, version, due_at) VALUES (?, ?, ?)',
                   (concept, item['version'], due))


def sync_schedules(database):
    """Start the delay for existing completions whose original times are unknown."""
    now = datetime.now(timezone.utc)
    due = _timestamp(now + DELAY)
    with connect(database) as db:
        _schema(db)
        completed = {row[0] for row in db.execute('SELECT concept FROM progress WHERE stage=5')}
        db.executemany('INSERT OR IGNORE INTO delayed_recall (concept, version, due_at) VALUES (?, ?, ?)',
                       ((concept, item['version'], due) for concept, item in questions().items()
                        if concept in completed))


def entries(database, *, now=None):
    timestamp = _timestamp(now or datetime.now(timezone.utc))
    with connect(database) as db:
        _schema(db)
        db.row_factory = sqlite3.Row
        rows = db.execute('SELECT * FROM delayed_recall ORDER BY due_at, concept').fetchall()
    return [
        dict(row, due=row['due_at'] <= timestamp, evidence=(
            'First delayed answer matched; reported unaided' if row['correct'] and row['assistance'] == 'unaided'
            else 'First delayed answer matched with help' if row['correct']
            else 'First delayed answer needs review' if row['submitted_at']
            else 'Not assessed yet'
        ))
        for row in rows if row['concept'] in questions()
        and row['version'] == questions()[row['concept']]['version']
    ]


def submit(database, concept, version, answer, confidence, assistance, *, now=None):
    item = questions().get(concept)
    if item is None or item['version'] != version or not answer.strip() or len(answer) > 500:
        return False
    if confidence not in CONFIDENCE or assistance not in ASSISTANCE:
        return False
    timestamp = _timestamp(now or datetime.now(timezone.utc))
    normalise = lambda value: ' '.join(value.casefold().split())
    correct = normalise(answer) in {normalise(value) for value in item['answers']}
    with connect(database) as db:
        _schema(db)
        changed = db.execute("""
            UPDATE delayed_recall SET submitted_at=?, answer=?, correct=?, confidence=?, assistance=?
            WHERE concept=? AND version=? AND due_at<=? AND submitted_at IS NULL
        """, (timestamp, answer, int(correct), confidence, assistance, concept, version, timestamp)).rowcount
    return changed == 1
