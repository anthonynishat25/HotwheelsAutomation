import os, re, html, json, hashlib, smtplib, ssl, urllib.request, urllib.parse
from html.parser import HTMLParser
from email.message import EmailMessage
PAGE = "https://creations.mattel.com/pages/rlc-overdrive"
class Text(HTMLParser):
    def __init__(self): super().__init__(); self.items=[]; self.skip=0
    def handle_starttag(self, tag, attrs):
        if tag in ('script','style','noscript','svg'): self.skip+=1
    def handle_endtag(self, tag):
        if tag in ('script','style','noscript','svg'): self.skip=max(0,self.skip-1)
    def handle_data(self, data):
        if not self.skip: self.items.append(data)
def send(subject,body):
    msg=EmailMessage(); msg['From']=os.environ['GMAIL_ADDRESS']; msg['To']='anthonynishat@gmail.com'; msg['Subject']=subject; msg.set_content(body)
    with smtplib.SMTP_SSL('smtp.gmail.com',465,context=ssl.create_default_context(),timeout=30) as s:
        s.login(os.environ['GMAIL_ADDRESS'],os.environ['GMAIL_APP_PASSWORD']); s.send_message(msg)
def api(url,token,payload=None):
    headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'}
    if payload is not None: headers['Content-Type']='application/json'
    req=urllib.request.Request(url,headers=headers,data=json.dumps(payload).encode() if payload is not None else None)
    with urllib.request.urlopen(req,timeout=25) as r: return json.load(r)
def main():
    mode=os.getenv('MONITOR_MODE','monitor')
    if mode=='test':
        send('Hot Wheels Overdrive: TEST email','Gmail delivery test succeeded. This is not an availability alert.'); print('Test email sent.'); return
    req=urllib.request.Request(PAGE,headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req,timeout=25) as r: source=r.read().decode('utf-8','replace')
    parser=Text(); parser.feed(source)
    text=re.sub(r'\s+',' ',html.unescape(' '.join(parser.items))).strip()
    if 'overdrive' not in text.lower(): raise RuntimeError('Unexpected Mattel page response; health check failed')
    if mode=='health':
        send('Hot Wheels Overdrive: daily health check','Mattel page fetched and Overdrive content verified for this daily run. This does not confirm 2027 availability or every scheduled run.\n'+PAGE)
        print('Daily health-check email sent.'); return
    matches=list(dict.fromkeys(text[max(0,m.start()-160):m.end()+220] for m in re.finditer(r'\b2027\b',text)))
    if not matches: print('Official landing page has no visible 2027 mention. No email.'); return
    digest=hashlib.sha256('\n'.join(matches).encode()).hexdigest()[:16]
    title='Overdrive 2027 page signal: '+digest
    token=os.environ['GH_TOKEN']; repo=os.environ['GITHUB_REPOSITORY']
    query=urllib.parse.quote('repo:'+repo+' in:title "'+title+'"')
    found=api('https://api.github.com/search/issues?q='+query,token)
    if any(i.get('title')==title for i in found.get('items',[])): print('2027 content unchanged; no email.'); return
    body='2027 mentioned on Mattel Overdrive page. NOT confirmation enrollment is open.\n\n'+'\n\n'.join(matches[:10])+'\n'+PAGE
    send('Hot Wheels Overdrive 2027: website update detected (not confirmed open)',body)
    api('https://api.github.com/repos/'+repo+'/issues',token,{'title':title,'body':body})
    print('2027 update email sent; issue recorded.')
if __name__=='__main__': main()
