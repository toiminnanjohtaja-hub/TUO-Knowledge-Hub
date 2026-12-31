"""Exercise the actual sync functions in isolation without using Drive, keys or network."""
import ast, io, json, os, random, re, time, urllib.request, urllib.parse, urllib.error, unittest
from pathlib import Path
from threading import Lock
from unittest.mock import patch
SOURCE=Path('review/search.py').read_text(encoding='utf-8')
TREE=ast.parse(SOURCE)
NAMES={'RequestBudgetExhausted','RetryExhausted','DriveBlocked','TransferBudgetExhausted','NoRedirect','get','public_version_matches','children','walk','eligible_cached','refresh_verified','next_outcome','outcome_due','media_plan','adaptive_budget','adaptive_pacing','metadata_pacing','deny_historical_cache','needs_processing','coverage_priority'}
CODE=compile(ast.Module(body=[node for node in TREE.body if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name in NAMES],type_ignores=[]),'review/search.py','exec')
class Sync(unittest.TestCase):
    def setUp(self):
        self.ns=dict(urllib=urllib,re=re,time=time,random=random,json=json,root='root',key='fake-key-only-for-offline-test',drive_media_token='',limit=20,MAX_MEDIA_REQUESTS=48,remaining_bytes=100000000,lock=Lock(),next_request=0.0,cooldown_until=0.0,blocked=False,metadata_calls=0,media_calls=0,traffic_events=0,media_interval=2.5,metadata_interval=0.55)
        exec(CODE,self.ns)
    def test_public_gate_requires_same_downloadable_version_and_parent(self):
        f=dict(id='fixture',version='7',md5Checksum='abc',parents=['p'],trashed=False,capabilities={'canDownload':True})
        self.ns['get']=lambda *args:json.dumps(f).encode()
        self.assertTrue(self.ns['public_version_matches'](f))
        for changed in [dict(f,version='8'),dict(f,trashed=True),dict(f,parents=['q']),dict(f,capabilities={'canDownload':False})]:
            self.ns['get']=lambda *args:json.dumps(changed).encode()
            self.assertFalse(self.ns['public_version_matches'](f))
    def test_missing_parent_requires_fresh_anonymous_listing(self):
        f=dict(id='fixture',version='7',md5Checksum='abc',parents=['p'],trashed=False,capabilities={'canDownload':True},_inventoryParent={'id':'p'})
        fresh={k:v for k,v in f.items() if k not in ('parents','_inventoryParent')}
        self.ns['get']=lambda *args:json.dumps(fresh).encode()
        calls=[]
        def children(batch):
            calls.append(batch)
            return [f]
        self.ns['children']=children
        self.assertTrue(self.ns['public_version_matches'](f))
        self.assertEqual(calls,[[{'id':'p'}]])
        for rows in [[],[dict(f,version='8')],[dict(f,md5Checksum='bad')],[dict(f,capabilities={'canDownload':False})],[dict(f,parents=['q'])]]:
            self.ns['children']=lambda batch:rows
            self.assertFalse(self.ns['public_version_matches'](f))
        self.ns['children']=children
        self.assertFalse(self.ns['public_version_matches']({k:v for k,v in f.items() if k!='_inventoryParent'}))
        self.ns['get']=lambda *args:json.dumps(dict(fresh,parents=['q'])).encode()
        self.assertFalse(self.ns['public_version_matches'](f))
        self.assertEqual(len(calls),1)
    def test_old_restricted_outcome_is_retried_only_when_publicly_downloadable(self):
        f=dict(version='7',capabilities={'canDownload':True})
        prior=dict(v='7',status='restricted',next=500)
        self.assertTrue(self.ns['outcome_due'](f,prior,100))
        self.assertFalse(self.ns['outcome_due'](dict(f,capabilities={'canDownload':False}),prior,100))
        self.assertFalse(self.ns['outcome_due'](f,dict(prior,status='public-gate-rejected'),100))
    def test_media_auth_only(self):
        self.ns['drive_media_token']='fake-short-lived-token'
        requests=[]
        class Response(io.BytesIO):
            def __enter__(self):return self
            def __exit__(self,*args):self.close()
        class Opener:
            def open(self,req,timeout):
                requests.append(dict(req.header_items()))
                return Response(b'{}')
        with patch('urllib.request.build_opener',return_value=Opener()),patch('time.sleep'):
            self.ns['get'](dict(id='fixture'),dict(fields='id'),True)
            self.ns['get'](dict(id='fixture'),dict(alt='media'),True)
        self.assertIn('X-goog-api-key',requests[0])
        self.assertNotIn('Authorization',requests[0])
        self.assertEqual(requests[1]['Authorization'],'Bearer fake-short-lived-token')
        self.assertNotIn('X-goog-api-key',requests[1])
    def test_multi_parent_pagination(self):
        calls=[]
        def get(f,query):
            calls.append(dict(query))
            return {'files':[dict(id='x',parents=['a'])],'nextPageToken':'p2'} if len(calls)==1 else {'files':[dict(id='y',parents=['b'])]}
        self.ns['get']=get
        self.assertEqual([x['id'] for x in self.ns['children']([dict(id='a'),dict(id='b')])],['x','y'])
        self.assertEqual(calls[0]['q'],"('a' in parents or 'b' in parents) and trashed=false")
        self.assertEqual(calls[1]['pageToken'],'p2')
    def test_foreign_parent(self):
        self.ns['get']=lambda f,q:{'files':[dict(id='x',parents=['unrelated'])]}
        with self.assertRaises(ValueError):self.ns['children']([dict(id='a')])
    def test_incomplete(self):
        self.ns['get']=lambda f,q:{'files':[],'incompleteSearch':True}
        with self.assertRaises(ValueError):self.ns['children']([dict(id='a')])
    def test_repeated_token(self):
        self.ns['get']=lambda f,q:{'files':[],'nextPageToken':'same'}
        with self.assertRaises(ValueError):self.ns['children']([dict(id='a')])
    def test_nested_inventory(self):
        folder='application/vnd.google-apps.folder'
        tree={'root':[dict(id='a',mimeType=folder),dict(id='b',mimeType=folder)],'a':[dict(id='c',mimeType=folder),dict(id='x',mimeType='text/plain')],'b':[dict(id='y',mimeType='text/plain')],'c':[dict(id='z',mimeType='text/plain')]}
        self.ns['children']=lambda batch:[x for f in batch for x in tree[f['id']]]
        self.assertEqual(set(self.ns['walk']()),{'x','y','z'})
    def test_cache_permission_version_and_timestamp(self):
        f=dict(version='7',capabilities={'canDownload':True})
        v=dict(v='7',ts=1000,content=['opaque'])
        ok=self.ns['eligible_cached']
        self.assertTrue(ok(f,v,2000))
        for bad in [None,dict(version='8',capabilities={'canDownload':True}),dict(f,resourceKey='k'),dict(f,capabilities={'canDownload':False})]:self.assertFalse(ok(bad,v,2000))
        renewed=self.ns['refresh_verified'](v,2000)
        self.assertEqual(renewed['extracted'],1000)
        self.assertEqual(renewed['ts'],2000)
        self.assertEqual(renewed['content'],v['content'])
    def test_failed_version_retry(self):
        f=dict(version='7')
        outcome=self.ns['next_outcome'](f,'empty',1000)
        due=self.ns['outcome_due']
        self.assertFalse(due(f,outcome,1001))
        self.assertTrue(due(dict(version='8'),outcome,1001))
        self.assertTrue(due(f,outcome,1000+7*86400))
    def test_traffic_circuit_does_not_retry(self):
        error=urllib.error.HTTPError('https://www.googleapis.com/',403,'forbidden',{},io.BytesIO(b'<html>automated queries</html>'))
        class Opener:
            def open(self,*args,**kwargs):raise error
        with patch('urllib.request.build_opener',return_value=Opener()) as opener,patch('time.sleep'):
            with self.assertRaises(urllib.error.HTTPError):self.ns['get'](dict(id='fixture'),dict(alt='media'),True)
            self.assertTrue(self.ns['blocked'])
            with self.assertRaises(self.ns['DriveBlocked']):self.ns['get'](dict(id='fixture'),dict(alt='media'),True)
            self.assertEqual(opener.call_count,1)
    def test_permission_denial_does_not_retry(self):
        error=urllib.error.HTTPError('https://www.googleapis.com/',403,'forbidden',{},io.BytesIO(b'{"error":{"errors":[{"reason":"insufficientFilePermissions"}]}}'))
        class Opener:
            def open(self,*args,**kwargs):raise error
        with patch('urllib.request.build_opener',return_value=Opener()) as opener,patch('time.sleep'):
            with self.assertRaises(urllib.error.HTTPError):self.ns['get'](dict(id='fixture'),dict(alt='media'),True)
            self.assertFalse(self.ns['blocked'])
            self.assertEqual(self.ns['traffic_events'],0)
            self.assertEqual(opener.call_count,1)
    def test_rate_limit_retry(self):
        class Response:
            def __enter__(self):return self
            def __exit__(self,*args):return False
            def read(self,n):return b'{"files":[]}'
        class Opener:
            n=0
            def open(self,*args,**kwargs):
                self.n+=1
                if self.n==1:raise urllib.error.HTTPError('https://www.googleapis.com/',429,'limited',{'Retry-After':'5'},io.BytesIO(b'{}'))
                return Response()
        o=Opener()
        with patch('urllib.request.build_opener',return_value=o),patch('time.sleep'):
            self.assertEqual(self.ns['get'](dict(id='fixture'),{}),{'files':[]})
        self.assertEqual(o.n,2)
        self.assertEqual(self.ns['traffic_events'],1)
        self.assertEqual(self.ns['metadata_calls'],2)
    def test_media_plan_has_no_wasted_capacity(self):
        plan=self.ns['media_plan']
        a=['approved'];d=['d'+str(i) for i in range(60)];im=['i'+str(i) for i in range(60)]
        self.assertEqual(len(plan(a,d,[],48)),48)
        self.assertEqual(len(plan(a,[],im,48)),48)
        mixed=plan(a,d,im,48)
        self.assertEqual(len(mixed),48)
        self.assertEqual(sum(x.startswith('i') for x in mixed),10)
        self.assertEqual(mixed[0],'approved')
        self.assertEqual(plan(a,d,im,1),a)
    def test_coverage_priority_first_visits_before_partial_retries(self):
        priority=self.ns['coverage_priority']
        f=dict(version='7')
        partial=dict(v='7',content=['opaque'],status='partial')
        self.assertEqual(priority(None,None,f),(0,0))
        self.assertEqual(priority(None,dict(v='6',next=500),f),(0,0))
        self.assertEqual(priority(None,dict(v='7',status='restricted',next=500),f),(0,0))
        self.assertLess(priority(None,dict(v='7',status='empty',next=100),f),priority(partial,dict(v='7',status='partial',next=1),f))
    def test_recovery_budget_balances_document_and_image_gaps(self):
        plan=self.ns['media_plan']
        a=['approved'];d=['d'+str(i) for i in range(60)];im=['i'+str(i) for i in range(60)]
        mixed=plan(a,d,im,24)
        self.assertEqual(len(mixed),24)
        self.assertEqual(sum(x.startswith('i') for x in mixed),6)
        self.assertEqual(len(plan(a,[],im,24)),24)
    def test_permanent_permission_backoff(self):
        f=dict(version='7')
        next_outcome=self.ns['next_outcome']
        self.assertEqual(next_outcome(f,'http-403-insufficientFilePermissions',1000)['next'],1000+7*86400)
        self.assertEqual(next_outcome(f,'http-403-userRateLimitExceeded',1000)['next'],1000+5*3600)
        self.assertEqual(next_outcome(f,'http-403-dailyLimitExceeded',1000)['next'],1000+86400)
        self.assertEqual(next_outcome(f,'http-429-',1000)['next'],1000+5*3600)
    def test_hard_quota_stops_run(self):
        error=urllib.error.HTTPError('https://www.googleapis.com/',403,'forbidden',{},io.BytesIO(b'{"error":{"errors":[{"reason":"dailyLimitExceeded"}]}}'))
        class Opener:
            def open(self,*args,**kwargs):raise error
        with patch('urllib.request.build_opener',return_value=Opener()) as opener,patch('time.sleep'):
            with self.assertRaises(urllib.error.HTTPError):self.ns['get'](dict(id='fixture'),dict(alt='media'),True)
            self.assertTrue(self.ns['blocked'])
            with self.assertRaises(self.ns['DriveBlocked']):self.ns['get'](dict(id='fixture'),{})
            self.assertEqual(opener.call_count,1)
    def test_adaptive_safe_capacity(self):
        f=self.ns['adaptive_budget']; now=200000
        healthy=dict(checked=now-100,media_budget=48,media_requests=48,new_content=20,blocked=False,traffic_events=0)
        self.assertEqual(f({},now),48)
        self.assertEqual(f(healthy,now),56)
        self.assertEqual(f(dict(healthy,media_budget=72,media_requests=72),now),72)
        self.assertEqual(f(dict(healthy,traffic_events=1),now),40)
        self.assertEqual(f(dict(healthy,blocked=True),now),40)
        self.assertEqual(f(dict(healthy,checked=now-90000),now),48)
        self.assertEqual(f(dict(healthy,media_budget=1000),now),48)
        self.assertEqual(f(dict(healthy,new_content=0),now),48)
    def test_pacing_recovers_gradually(self):
        pacing=self.ns['adaptive_pacing']; now=200000
        healthy=dict(checked=now-100,media_interval=6,new_content=20,blocked=False,traffic_events=0)
        self.assertEqual(pacing({},now),2.5)
        self.assertEqual(pacing(healthy,now),5.5)
        self.assertEqual(pacing(dict(healthy,blocked=True),now),9)
        self.assertEqual(pacing(dict(healthy,traffic_events=1,media_interval=9),now),10)
        self.assertEqual(pacing(dict(healthy,checked=now-90000),now),2.5)
        self.assertEqual(pacing(dict(healthy,media_interval=1000),now),2.5)
    def test_historical_cache_denial(self):
        denied=self.ns['deny_historical_cache']
        for status in ('http-403-insufficientFilePermissions','http-401','http-404','screened-no-full-text','restricted-or-large'):
            self.assertTrue(denied(dict(status=status)),status)
        for status in ('http-403-html_automatedQueries','http-403-userRateLimitExceeded','http-403-dailyLimitExceeded','http-429','partial','readable'):
            self.assertFalse(denied(dict(status=status)),status)
    def test_complete_cache_no_age_churn(self):
        f=dict(version='7')
        old=dict(v='7',ts=1000,extracted=1,content=['opaque'],status='readable')
        needs=self.ns['needs_processing']
        self.assertFalse(needs(old,None,f,10000000))
        self.assertTrue(needs(dict(old,status='partial'),None,f,10000000))
        self.assertTrue(needs(None,None,f,10000000))
        self.assertFalse(needs(None,dict(v='7',next=10000001),f,10000000))
    def test_metadata_pacing(self):
        p=self.ns['metadata_pacing']
        self.assertEqual(p(2.5),0.55)
        self.assertEqual(p(6),1.2)
        self.assertEqual(p(10),1.5)

    def test_request_budget(self):
        self.ns['limit']=0
        with patch('urllib.request.build_opener') as opener:
            with self.assertRaises(self.ns['RequestBudgetExhausted']):self.ns['get'](dict(id='fixture'),{})
            opener.assert_not_called()
    def test_media_budget_preserves_metadata_access(self):
        self.ns['media_calls']=48
        with patch('urllib.request.build_opener') as opener:
            with self.assertRaises(self.ns['RequestBudgetExhausted']):self.ns['get'](dict(id='fixture'),dict(alt='media'),True)
            opener.assert_not_called()
        class Response:
            def __enter__(self):return self
            def __exit__(self,*args):return False
            def read(self,n):return b'{"files":[]}'
        class Opener:
            def open(self,*args,**kwargs):return Response()
        with patch('urllib.request.build_opener',return_value=Opener()),patch('time.sleep'):
            self.assertEqual(self.ns['get'](dict(id='fixture'),{}),{'files':[]})
    def test_transfer_budget(self):
        self.ns['remaining_bytes']=0
        with patch('urllib.request.build_opener') as opener:
            with self.assertRaises(self.ns['TransferBudgetExhausted']):self.ns['get'](dict(id='fixture'),dict(alt='media'),True)
            opener.assert_not_called()
if __name__=='__main__':unittest.main()
