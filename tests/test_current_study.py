import unittest
import test_learning
from core.learning import lessons, progress, recent_attempts, advance
from core.experience import study_routes, recommend, setting

class CurrentStudyTests(unittest.TestCase):
    setUp=test_learning.LearningTests.setUp
    token=test_learning.LearningTests.token
    post=test_learning.LearningTests.post

    def test_routes_reach_current_content_without_awarding_prerequisites(self):
        routes=study_routes();content={x['id']:x for x in lessons()}
        self.assertEqual(sum(len(x['concepts']) for x in routes.values()),30)
        for key,lane in routes.items():
            self.assertTrue(all(id in content for id in lane['concepts']))
            response=self.post('/study',{'focus':key})
            self.assertEqual(response.status_code,302)
            self.assertEqual(progress(self.db),{})
            picks=recommend({},'foundations',focus=key)
            self.assertEqual([x['id'] for x in picks],lane['concepts'][:3])
            self.assertLessEqual(len(picks),3)
            self.assertIn(content[lane['concepts'][0]]['title'].encode(),self.client.get('/').data)
        self.assertEqual(self.post('/study',{'focus':'missing'}).status_code,400)
        self.assertEqual(self.post('/study',{'focus':''}).status_code,302)

    def test_content_is_connected_and_choices_are_answerable(self):
        content={x['id']:x for x in lessons()}
        def walk(id,trail):
            self.assertNotIn(id,trail,'Prerequisite cycle')
            for dependency in content[id]['prerequisites']:
                self.assertIn(dependency,content)
                walk(dependency,trail+[id])
        for id,item in content.items():
            walk(id,[])
            if not item.get('choices'):continue
            self.assertTrue(item['misconception'])
            self.assertTrue(item['plain'])
            for stage in (3,4,5):
                key={3:'answer',4:'reinforce_answer',5:'checkpoint_answer'}[stage]
                choices=item['choices'][str(stage)]
                self.assertEqual(len(choices),3)
                self.assertEqual(len({o['value'] for o in choices}),3)
                self.assertEqual(sum(o['value']==item[key] for o in choices),1)

    def test_wrong_answer_keeps_progress_and_records_qualified_evidence(self):
        id='cloud-casb-ztna';item=next(x for x in lessons() if x['id']==id)
        for stage in (1,2):self.post('/learn/'+id,{'stage':str(stage)})
        wrong=next(o['value'] for o in item['choices']['3'] if o['value']!=item['answer'])
        response=self.post('/learn/'+id,{'stage':'3','answer':wrong,'confidence':'guess','assistance':'notes','reflection':'I confused the application gate with cloud-use policy.'})
        self.assertIn(b'Not quite.',response.data)
        self.assertEqual(progress(self.db)[id],2)
        attempt=recent_attempts(self.db)[0]
        self.assertEqual(attempt['correct'],0)
        self.assertEqual(attempt['assistance'],'notes')
        self.assertEqual(attempt['confidence'],'guess')
        self.assertEqual(self.post('/learn/'+id,{'stage':'3','answer':item['answer']}).status_code,302)
        attempt=recent_attempts(self.db)[0]
        self.assertEqual(attempt['correct'],1)
        self.assertEqual(attempt['assistance'],'unrecorded')
        self.assertEqual(progress(self.db)[id],3)
        self.assertIn(b'cloud-use policy',self.client.get('/study').data)
        self.assertEqual(self.post('/learn/'+id,{'stage':'4','answer':'anything','assistance':'pretend-independent'}).status_code,400)

    def test_attempts_are_isolated_between_accounts(self):
        from core.learning import record_attempt
        record_attempt(self.db,'cloud-casb-ztna',3,'CASB',True,reflection='guest-only-note')
        self.post('/account',{'action':'register','username':'new_learner','password':'a-long-test-password'})
        self.assertNotIn(b'guest-only-note',self.client.get('/study').data)
        self.assertIn(b'Your answers, confidence',self.client.get('/study').data)

    def test_choices_work_in_quickfire_and_do_not_advance_lesson_progress(self):
        from core.engine import build_scenario_list
        questions=build_scenario_list(['security'],'practising')
        index=next(i for i,q in enumerate(questions) if q['id']=='cloud-casb-ztna')
        from unittest.mock import patch
        with patch('random.sample', return_value=[index]):
            self.client.post('/start',data={'modules':'security','difficulty':'practising','time_limit':'300'})
        response=self.client.get('/scenario/0')
        self.assertIn(b'quickfire-answer',response.data)
        answer=questions[index]['concept']['answer']
        result=self.client.post('/api/validate',json={'index':0,'command':answer})
        self.assertTrue(result.get_json()['correct'])
        self.assertEqual(progress(self.db),{})

    def test_focused_completion_does_not_claim_entire_library_complete(self):
        lane=study_routes()['ccna']
        for id in lane['concepts']:
            for stage in range(1,6):advance(self.db,id,stage)
        setting(self.db,'study_focus','ccna')
        response=self.client.get('/')
        self.assertIn('this focused route'.encode(),response.data)
        self.assertNotIn('worked through the starter library'.encode(),response.data)

    def test_ai_heading_is_renamed(self):
        self.assertIn(b'Utilising AI',self.client.get('/').data)
        self.assertIn(b'Utilising AI',self.client.get('/pathway/ai').data)
        self.assertNotIn(b'Human + AI',self.client.get('/').data)
