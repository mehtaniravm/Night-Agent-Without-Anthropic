# agents/issue_agent.py — GEMINI VERSION
import google.generativeai as genai
import os, json, subprocess, glob
from github import Github

genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel("gemini-1.5-flash")

SERVICE_MAP = {
    "login":"user-service",   "register":"user-service", "jwt":"user-service",
    "password":"user-service","auth":"user-service",     "token":"user-service",
    "macro":"macro-service",  "calorie":"macro-service", "fat":"macro-service",
    "protein":"macro-service","carb":"macro-service",    "food":"macro-service",
    "report":"analytics-service","goal":"analytics-service",
    "analytics":"analytics-service","weekly":"analytics-service",
    "gateway":"gateway","route":"gateway","cors":"gateway",
}

def detect_service(text):
    scores = {}
    for kw, svc in SERVICE_MAP.items():
        if kw in text.lower(): scores[svc] = scores.get(svc,0)+1
    return max(scores, key=scores.get) if scores else "macro-service"

def get_files(service, max_files=6):
    files = glob.glob(f"{service}/src/main/java/**/*.java", recursive=True)
    priority = [f for f in files if "Service" in f or "Controller" in f]
    rest = [f for f in files if f not in priority]
    return (priority+rest)[:max_files]

issue_num   = int(os.environ["ISSUE_NUMBER"])
issue_title = os.environ["ISSUE_TITLE"]
issue_body  = os.environ["ISSUE_BODY"]
repo_name   = os.environ["REPO_NAME"]
branch      = f"fix/issue-{issue_num}"

svc = detect_service(issue_title+" "+issue_body)
print(f"Detected service: {svc}")
ctx = ""
for f in get_files(svc):
    if os.path.exists(f): ctx += f"\n\n=== {f} ===\n" + open(f).read()
if len(ctx)>12000: ctx = ctx[:12000]+"\n...[truncated]"

response = model.generate_content(f"""
You are a senior Java/Spring Boot engineer. Fix this GitHub issue.
Service: {svc}  Issue: {issue_title}  Details: {issue_body}
Code: {ctx}
Respond ONLY with valid JSON (no markdown, no explanation):
{{"analysis":"root cause","files":[{{"path":"relative/path.java","content":"FULL FILE"}}],"pr_title":"fix: desc","pr_body":"what changed"}}
""")
raw = response.text
if "```json" in raw: raw = raw.split("```json")[1].split("```")[0]
elif "```" in raw: raw = raw.split("```")[1].split("```")[0]
fix = json.loads(raw.strip())

for f in fix["files"]:
    os.makedirs(os.path.dirname(f["path"]), exist_ok=True)
    open(f["path"],"w").write(f["content"])

subprocess.run(["git","config","user.email","ai-agent@github.com"],check=True)
subprocess.run(["git","config","user.name","Gemini AI Agent"],check=True)
subprocess.run(["git","checkout","-b",branch],check=True)
for f in fix["files"]: subprocess.run(["git","add",f["path"]],check=True)
subprocess.run(["git","commit","-m",f"fix(#{issue_num}): {issue_title}"],check=True)
subprocess.run(["git","push","origin",branch],check=True)

gh=Github(os.environ["GH_TOKEN"])
repo=gh.get_repo(repo_name)
pr=repo.create_pull(title=fix["pr_title"],body=f"Resolves #{issue_num}\n\n{fix['pr_body']}",head=branch,base="main")
repo.get_issue(issue_num).create_comment(f"Robot [Gemini] Fix generated PR #{pr.number}: {pr.html_url}\n\n{fix['analysis']}")
print(f"PR #{pr.number} created")
