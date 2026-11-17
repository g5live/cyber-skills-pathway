import json
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from test_app import load_application
from backup_progress import snapshot
from core import practical, recall
from core.learning import advance, lessons, progress


class LearningEvidenceTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.db = str(self.root / 'progress.sqlite3')
        self.app = load_application().app
        self.app.config.update(TESTING=True, SECRET_KEY='testing', PROGRESS_DB=self.db)

    def post(self, client, url, data):
        client.get('/account')
        with client.session_transaction() as session:
            token = session['learning_csrf']
        return client.post(url, data={**data, 'csrf': token})

    def test_first_delayed_attempt_is_due_once_and_does_not_complete_lesson(self):
        concept = 'linux-navigation'
        now = datetime(2026, 11, 17, tzinfo=timezone.utc)
        recall.schedule(self.db, concept, now=now)
        recall.schedule(self.db, concept, now=now + timedelta(hours=12))
        due = now + timedelta(hours=48)
        self.assertFalse(recall.submit(self.db, concept, 1, 'pwd', 'guess', 'unaided',
                                       now=due - timedelta(seconds=1)))
        self.assertTrue(recall.submit(self.db, concept, 1, 'ls', 'confident', 'unaided', now=due))
        self.assertFalse(recall.submit(self.db, concept, 1, 'pwd', 'sure', 'unaided', now=due))
        self.assertFalse(recall.submit(self.db, concept, 1, 'pwd', 'confident', 'unaided', now=due))
        entry, = recall.entries(self.db, now=due)
        self.assertEqual((entry['answer'], entry['correct'], entry['confidence']), ('ls', 0, 'confident'))
        self.assertEqual(progress(self.db), {})

    def test_recall_route_hides_feedback_until_first_due_submission(self):
        client = self.app.test_client()
        concept = 'linux-navigation'
        self.assertEqual(client.get(f'/recall/{concept}').status_code, 404)
        for stage in range(1, 6):
            advance(self.db, concept, stage)
        recall.schedule(self.db, concept, now=datetime.now(timezone.utc) - timedelta(days=3))
        url = f'/recall/{concept}'
        self.assertNotIn(b'Expected:', client.get(url).data)
        self.assertEqual(self.post(client, url, {
            'version': 1, 'answer': 'pwd', 'confidence': 'unsure', 'assistance': 'notes',
        }).status_code, 302)
        result = client.get(url).data
        self.assertIn(b'Expected:', result)
        self.assertIn(b'First delayed answer matched with help', result)
        self.assertEqual(progress(self.db), {concept: 5})

    def test_practical_keeps_reasoning_distinct_and_does_not_replace_first_attempt(self):
        concept = 'subnet-host-budget'
        client = self.app.test_client()
        url = f'/practical/{concept}'
        self.assertNotIn(b'The fields are checked', client.get(url).data)
        fields = {'part-0': '6', 'part-1': '/26', 'part-2': '192.0.2.1', 'part-3': 'wrong',
                  'reasoning': 'Six host bits fit.', 'assistance': 'notes'}
        self.assertEqual(self.post(client, url, fields).status_code, 302)
        self.assertEqual(practical.result(self.db, concept)['matched'], 3)
        self.assertEqual(self.post(client, url, {**fields, 'part-3': '192.0.2.62'}).status_code, 400)
        self.assertIn(b'explanation itself is not graded', client.get(url).data)
        self.assertEqual(progress(self.db), {})

    def test_objective_sets_are_contiguous_and_have_distinct_lead_lessons(self):
        root = Path(__file__).resolve().parents[1]
        index = json.loads((root / 'data/exam-objectives.json').read_text())
        items = {item['id']: item for item in lessons()}
        for exam, counts in {'security_plus': (4, 5, 4, 9, 6), 'ccna': (13, 9, 5, 9, 10, 7)}.items():
            rows = index[exam]['objectives']
            self.assertEqual([row['id'] for row in rows],
                             [f'{i}.{j}' for i, n in enumerate(counts, 1) for j in range(1, n+1)])
            self.assertEqual(len(rows), len({row['lesson'] for row in rows}))
            for row in rows:
                self.assertIn(items[row['lesson']]['path'], ('foundations', 'security', 'network', 'practitioner'))
        self.assertLessEqual(recall.questions().keys(), items.keys())
        self.assertLessEqual(practical.exercises().keys(), items.keys())

    def test_account_export_excludes_other_records_and_recovery_revokes_session(self):
        a, b = self.app.test_client(), self.app.test_client()
        self.assertEqual(a.get('/account/export').status_code, 401)
        for client, name in ((a, 'alpha'), (b, 'bravo')):
            self.assertEqual(self.post(client, '/account', {
                'action': 'register', 'username': name, 'password': 'initial-test-password',
            }).status_code, 302)
        self.assertEqual(self.post(a, '/learn/linux-navigation', {'stage': '1'}).status_code, 302)
        export = a.get('/account/export')
        self.assertEqual(export.headers['Cache-Control'], 'no-store')
        self.assertEqual(export.json['records']['progress'], [{'concept': 'linux-navigation', 'stage': 1}])
        self.assertNotIn(b'password', export.data)
        self.assertEqual(b.get('/account/export').json['records']['progress'], [])

        runner = self.app.test_cli_runner()
        result = runner.invoke(args=['recover-learner','alpha'], input='new-local-password\nnew-local-password\n')
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertEqual(a.get('/account/export').status_code, 401)
        self.assertEqual(self.post(a, '/account', {
            'action':'login', 'username':'alpha', 'password':'new-local-password',
        }).status_code, 302)
        self.assertEqual(a.get('/account/export').json['records']['progress'],
                         [{'concept': 'linux-navigation', 'stage': 1}])

    def test_offline_snapshot_can_be_restored_without_overwriting(self):
        advance(self.db, 'linux-navigation', 1)
        owner = Path(self.db).with_name('progress-learners')
        owner.mkdir()
        learner_db = owner / ('a' * 32 + '.sqlite3')
        advance(str(learner_db), 'subnets', 1)
        backup = snapshot(Path(self.db), self.root / 'backup')
        restored = snapshot(backup, self.root / 'restored')
        self.assertEqual(progress(restored), {'linux-navigation': 1})
        self.assertEqual(progress(restored.parent / owner.name / learner_db.name), {'subnets': 1})
        with self.assertRaises(FileExistsError):
            snapshot(backup, self.root / 'restored')

    def test_private_wsgi_rejects_untrusted_hosts_and_guest_learning(self):
        import os
        import subprocess
        import sys

        env = dict(os.environ, SECRET_KEY='test-key-for-local-staging-only-00000000',
                   PROGRESS_DB=self.db, PATHWAY_TRUSTED_HOSTS='staging.example')
        check = subprocess.run([sys.executable, '-c', """
from wsgi import app
client = app.test_client()
site = 'https://staging.example'
assert client.get('/healthz', base_url=site).status_code == 200
assert client.get('/healthz', base_url='https://untrusted.example').status_code == 400
assert client.get('/', base_url=site).status_code == 302
assert client.get('/tutor/ai-brief', base_url=site).status_code == 404
response = client.get('/account', base_url=site)
assert 'Secure' in response.headers['Set-Cookie']
assert b'Create account' not in response.data
with client.session_transaction(base_url=site) as session:
    csrf = session['learning_csrf']
assert client.post('/account', base_url=site, data={
    'csrf': csrf, 'action': 'register', 'username': 'learner', 'password': 'test-only-password',
}).status_code == 403
"""], env=env, capture_output=True, text=True, timeout=10)
        self.assertEqual(check.returncode, 0, check.stderr)
