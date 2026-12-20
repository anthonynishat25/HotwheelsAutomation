import json, os, smtplib, ssl, urllib.request, urllib.error
from email.message import EmailMessage

PRODUCT = "https://creations.mattel.com/products/red-line-club-overdrive-jkj41"
API = PRODUCT + ".js"
TITLE = "2027 Hot Wheels RLC Overdrive available"

def get_json(url, token=None):
    headers = {"User-Agent": "Mozilla/5.0 (compatible; personal availability monitor)", "Accept": "application/json"}
    if token: headers.update({"Authorization": "Bearer " + token, "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as response:
        return json.load(response)

def main():
    data = get_json(API)
    title = str(data.get("title", ""))
    desc = str(data.get("description", ""))
    if "overdrive" not in title.lower() or "2027" not in (title + " " + desc):
        print("Cannot verify this is the 2027 Overdrive listing; no alert."); return
    variants = data.get("variants") or []
    if not any(v.get("available") is True for v in variants):
        print("2027 listing not marked available; no alert."); return
    token = os.environ["GH_TOKEN"]
    repo = os.environ["GITHUB_REPOSITORY"]
    issues_url = f"https://api.github.com/repos/{repo}/issues"
    issues = get_json(issues_url + "?state=all&per_page=100", token)
    if any(i.get("title") == TITLE for i in issues):
        print("Already alerted; no duplicate email."); return
    msg = EmailMessage()
    msg["Subject"] = "Hot Wheels 2027 Overdrive: availability detected"
    msg["From"] = os.environ["GMAIL_ADDRESS"]
    msg["To"] = "anthonynishat@gmail.com"
    msg.set_content("The official Mattel product data now marks a 2027 Overdrive variant available. Check enrollment and RLC eligibility immediately:\n" + PRODUCT + "\n\nAvailability may change; this is not a purchase guarantee.")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=30) as smtp:
        smtp.login(os.environ["GMAIL_ADDRESS"], os.environ["GMAIL_APP_PASSWORD"])
        smtp.send_message(msg)
    body = json.dumps({"title": TITLE, "body": "Alert sent to configured address. Check " + PRODUCT}) .encode()
    req = urllib.request.Request(issues_url, data=body, headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json", "Content-Type": "application/json", "X-GitHub-Api-Version": "2022-11-28"}, method="POST")
    with urllib.request.urlopen(req, timeout=20) as response: print("Email sent; deduplication issue created:", response.status)

if __name__ == "__main__": main()
