"""Obtain one short-lived Drive read-only token from GitHub OIDC. No key files."""
import os, json, urllib.request, urllib.parse
PROVIDER='//iam.googleapis.com/projects/593125263756/locations/global/workloadIdentityPools/tuo-hub-github/providers/github-actions'
ACCOUNT='tuo-hub-public-drive-reader@tuo-knowledge-hub.iam.gserviceaccount.com'
def obtain_drive_token():
    def request(url,headers,data=None):
        with urllib.request.urlopen(urllib.request.Request(url,headers=headers,data=data),timeout=30) as response:
            value=response.read(65537)
            if len(value)>65536:raise ValueError('oversized response')
            return json.loads(value)
    try:
        url=os.environ['ACTIONS_ID_TOKEN_REQUEST_URL']+'&'+urllib.parse.urlencode({'audience':'https:'+PROVIDER})
        jwt=request(url,{'Authorization':'Bearer '+os.environ['ACTIONS_ID_TOKEN_REQUEST_TOKEN']})['value']
        sts=request('https://sts.googleapis.com/v1/token',{'Content-Type':'application/x-www-form-urlencoded'},urllib.parse.urlencode({'audience':PROVIDER,'grant_type':'urn:ietf:params:oauth:grant-type:token-exchange','requested_token_type':'urn:ietf:params:oauth:token-type:access_token','scope':'https://www.googleapis.com/auth/cloud-platform','subject_token_type':'urn:ietf:params:oauth:token-type:jwt','subject_token':jwt}).encode())['access_token']
        return request('https://iamcredentials.googleapis.com/v1/projects/-/serviceAccounts/'+ACCOUNT+':generateAccessToken',{'Authorization':'Bearer '+sts,'Content-Type':'application/json'},json.dumps({'scope':['https://www.googleapis.com/auth/drive.readonly'],'lifetime':'3600s'}).encode())['accessToken']
    except Exception:
        # Failure must not print tokens, URL with OIDC query, or response bodies;
        # never switch identity to bypass an API denial.
        raise SystemExit('Drive service authentication failed; no data published') from None
