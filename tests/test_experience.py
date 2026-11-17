import os
import math
import json
from unittest.mock import patch
import unittest
import test_learning
from core.learning import advance, lessons, progress
from core.experience import experience, setting, recommend, adapted

class ExperienceTests(unittest.TestCase):
    setUp = test_learning.LearningTests.setUp
    token = test_learning.LearningTests.token
    post = test_learning.LearningTests.post
    def test_recommendations_are_bounded_ready_and_in_progress_first(self):
        content=lessons();records={'permissions':1}
        picks=recommend(records,'foundations')
        self.assertLessEqual(len(picks),3)
        self.assertEqual(picks[0]['id'],'permissions')
        self.assertEqual(recommend({x['id']:5 for x in content},'foundations'),[])
        for item in recommend({},'ai'):
            self.assertFalse(item['prerequisites'])
        self.assertEqual(recommend({},'ai')[0]['id'],'ai-brief')

    def test_auto_level_uses_completion_and_manual_override_is_respected(self):
        self.assertEqual(experience(self.db),'beginner')
        intermediate_count=math.ceil(len(lessons())*.25)
        pro_count=math.ceil(len(lessons())*.65)
        for item in lessons()[:intermediate_count]:
            for stage in range(1,6):advance(self.db,item['id'],stage)
        self.assertEqual(experience(self.db),'intermediate')
        for item in lessons()[intermediate_count:pro_count]:
            for stage in range(1,6):advance(self.db,item['id'],stage)
        self.assertEqual(experience(self.db),'pro')
        setting(self.db,'level','beginner')
        self.assertEqual(experience(self.db),'beginner')
        self.assertEqual(self.post('/preferences',{'level':'auto','theme':'dark'}).status_code,302)
        self.assertEqual(experience(self.db),'pro')
        self.assertEqual(self.post('/preferences',{'level':'expert','theme':'dark'}).status_code,400)

    def register(self,client,name):
        client.get('/')
        with client.session_transaction() as s:token=s['learning_csrf']
        return client.post('/account',data={'csrf':token,'action':'register','username':name,'password':'a-long-test-password'})

    def test_accounts_keep_progress_and_preferences_separate(self):
        a=self.client;b=self.app.test_client()
        self.assertEqual(self.register(a,'learner_a').status_code,302)
        self.assertEqual(self.post('/learn/linux-navigation',{'stage':'1'}).status_code,302)
        self.post('/preferences',{'level':'pro','theme':'dark'})
        self.assertIn(b'experience-pro',a.get('/').data)
        self.assertEqual(self.register(b,'learner_b').status_code,302)
        self.assertIn(b'experience-beginner',b.get('/').data)
        self.assertIn(b'0/5 activities completed',b.get('/').data)
        self.assertEqual(progress(self.db),{})
        a.get('/')
        with a.session_transaction() as s:token=s['learning_csrf']
        self.assertEqual(a.post('/logout',data={'csrf':token}).status_code,302)
        a.get('/')
        with a.session_transaction() as s:token=s['learning_csrf']
        result=a.post('/account',data={'csrf':token,'action':'login','username':'learner_a','password':'a-long-test-password'})
        self.assertEqual(result.status_code,302)
        self.assertIn(b'experience-pro',a.get('/').data)
        self.assertIn(b'1/5 activities completed',a.get('/').data)

    def test_accounts_require_valid_token_and_password_and_escape_name(self):
        self.assertEqual(self.client.post('/account',data={'action':'register'}).status_code,400)
        response=self.post('/account',{'action':'register','username':'<script>','password':'short'})
        self.assertIn(b'12',response.data)
        self.register(self.client,'same_name')
        other=self.app.test_client()
        self.assertIn(b'already in use',self.register(other,'same_name').data)
        response=self.post('/account',{'action':'login','username':'same_name','password':'incorrect-long-password'})
        self.assertIn(b'not recognised',response.data)

    def test_tutor_opt_in_disabled_and_mocked_success(self):
        with patch.dict(os.environ,{},clear=True):
            page=self.client.get('/tutor/ai-brief')
            self.assertIn(b'Not connected yet',page.data)
            self.assertIn(b'not connected',self.post('/tutor/ai-brief',{'question':'Help','consent':'yes'}).data)
        with patch.dict(os.environ,{'OPENAI_API_KEY':'test-not-a-real-key','OPENAI_TUTOR_MODEL':'configured-test-model'}):
            with patch('core.tutor.tutor_response',return_value='<script>not executable</script>') as call:
                self.assertIn(b'sharing confirmation',self.post('/tutor/ai-brief',{'question':'Help'}).data)
                call.assert_not_called()
                result=self.post('/tutor/ai-brief',{'question':'Help','consent':'yes'})
                self.assertIn(b'&lt;script&gt;',result.data)
                call.assert_called_once()
                self.assertEqual(progress(self.db),{})
        self.assertEqual(self.client.get('/tutor/unknown').status_code,404)

    def test_tutor_http_contract_and_failure(self):
        from core.tutor import tutor_response
        from urllib.error import URLError
        from unittest.mock import MagicMock
        response=MagicMock();response.__enter__.return_value.read.return_value=json.dumps({'output':[{'type':'message','content':[{'type':'output_text','text':'A useful hint.'}]}]}).encode()
        with patch.dict(os.environ,{'OPENAI_API_KEY':'fake','OPENAI_TUTOR_MODEL':'configured-model'}):
            with patch('core.tutor.urlopen',return_value=response) as http:
                self.assertEqual(tutor_response(lessons()[0],'Explain this','beginner'),'A useful hint.')
                body=json.loads(http.call_args.args[0].data)
                self.assertFalse(body['store']);self.assertNotIn('tools',body)
                self.assertNotIn('fake',body['instructions'])
            with patch('core.tutor.tutor_response',side_effect=URLError('offline')):
                result=self.post('/tutor/ai-brief',{'question':'Explain','consent':'yes'})
                self.assertIn(b'could not reply',result.data)
                self.assertEqual(progress(self.db),{})

    def test_downloads_are_standalone_and_slug_is_allowlisted(self):
        self.assertEqual(self.client.get('/resources').status_code,200)
        for slug in ('bash','python','recon','windows','sqli'):
            self.assertEqual(self.client.get('/resources/'+slug).status_code,200)
            result=self.client.get('/resources/'+slug+'?download=1')
            self.assertIn('attachment',result.headers['Content-Disposition'])
            self.assertIn(b'data:image/png;base64,',result.data)
        self.assertEqual(self.client.get('/resources/not-a-guide').status_code,404)

    def test_style_changes_questions_without_changing_answers(self):
        for item in lessons():
            self.assertNotEqual(adapted(item,'beginner')['practice'],adapted(item,'pro')['practice'])
            self.assertEqual(adapted(item,'beginner')['answer'],adapted(item,'pro')['answer'])
        self.assertEqual(self.client.get('/').data.count(b'data-recommendation'),3)
