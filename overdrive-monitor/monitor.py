import hashlib, html, json, os, re, smtplib, ssl, urllib.request
from email.message import EmailMessage
from html.parser import HTMLParser

PAGE = "https://creations.mattel.com/pages/rlc-overdrive"
PREFIX = "Overdrive 2027 page signal: "

class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]; self.hidden=0
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "svg"): self.hidden+=1
    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg"): self.hidden=max(0,self.hidden-1)
    def handle_data(self, data):
        if not self.hidden: self.parts.append(data)

def api(url, token, data=None):
    headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"}
    if data is not None: headers["Content-Type"]="application/json"
    req=urllib.request.Request(url,headers=headers,data=json.dumps(data).encode() if data is not None else None)
    with urllib.request.urlopen(req,timeout=25) as r: return json.load(r)

def main():
    req=urllib.request.Request(PAGE,headers={"User-Agent":"Mozilla/5.0 (compatible; personal availability monitor)"})
    with urllib.request.urlopen(req,timeout=25) as r: source=r.read().decode("utf-8","replace")
    parser=VisibleText(); parser.feed(source)
    text=re.sub(r"\s+"," ",html.unescape(" ".join(parser.parts))).strip()
    matches=[]
    for m in re.finditer(r"\b2027\b",text):
        snippet=text[max(0,m.start()-160):min(len(text),m.end()+220)].strip()
        if snippet not in matches: matches.append(snippet)
    if not matches:
        print("Official landing page has no visible 2027 mention. No email."); return
    digest=hashlib.sha256("\n".join(matches).encode()).hexdigest()[:16]
    title=PREFIX+digest
    token=os.environ["GH_TOKEN"]; repo=os.environ["GITHUB_REPOSITORY"]
    endpoint=f"https://api.github.com/repos/{repo}/issues"
    # Search for an exact previously recorded signal to avoid repeat notifications.
    found=api("https://api.github.com/search/issues?q="+urllib.parse.quote(f'repo:{repo} in:title "{title}"'),token)
    if any(i.get("title")==title for i in found.get("items",[])):
        print("2027 content unchanged since last alert. No email."); return
    msg=EmailMessage(); msg["From"]=os.environ["GMAIL_ADDRESS"]; msg["To"]="anthonynishat@gmail.com"
    msg["Subject"]="Hot Wheels Overdrive 2027: website update detected (not confirmed open)"
    msg.set_content("Mattel's official Overdrive page contains 2027 text. This is NOT proof that enrollment is open.\n\n"+"\n\n".join(matches[:10])+"\n\nReview: "+PAGE)
    with smtplib.SMTP_SSL("smtp.gmail.com",465,context=ssl.create_default_context(),timeout=30) as smtp:
        smtp.login(os.environ["GMAIL_ADDRESS"],os.environ["GMAIL_APP_PASSWORD"]);smtp.send_message(msg)
    api(endpoint,token,{"title":title,"body":"2027 page text observed; notification sent. Not confirmation of enrollment.\n\n"+"\n\n".join(matches[:10])})
    print("2027 page-change email sent and recorded.")

if __name__=="__main__":
    import urllib.parse
    main()
