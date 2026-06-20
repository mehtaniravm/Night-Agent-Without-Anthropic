# agents/review_agent.py — GEMINI VERSION
import google.generativeai as genai
import os
from github import Github

genai.configure(api_key=os.environ["GEMINI_API_KEY"])
model = genai.GenerativeModel("gemini-1.5-flash")

pr_number   = int(os.environ["PR_NUMBER"])
pr_title    = os.environ["PR_TITLE"]
repo_name   = os.environ["REPO_NAME"]
test_passed = os.environ.get("TEST_PASSED","false").lower()=="true"
diff  = open("/tmp/pr_diff.txt").read() if os.path.exists("/tmp/pr_diff.txt") else ""
tests = open("/tmp/test_results.txt").read() if os.path.exists("/tmp/test_results.txt") else ""
if len(diff)>8000: diff=diff[:8000]+"\n...[truncated]"

response = model.generate_content(f"""
You are a senior Java/Spring Boot engineer reviewing a PR.
PR: {pr_title}  Tests passed: {test_passed}
Test output: {tests[-1500:]}
Diff: {diff}
Format:
VERDICT: APPROVE or REQUEST_CHANGES
SUMMARY: 2-3 sentences
ISSUES FOUND: specific problems or None
SUGGESTIONS: optional
""")
review=response.text
verdict="APPROVE" if "VERDICT: APPROVE" in review else "REQUEST_CHANGES"
badge="Tests Passed" if test_passed else "Tests Failed"
gh=Github(os.environ["GH_TOKEN"])
repo=gh.get_repo(repo_name)
pr=repo.get_pull(pr_number)
body=f"""## Robot Gemini AI Code Review
Verdict: {"APPROVED" if verdict=="APPROVE" else "CHANGES REQUESTED"}
Tests: {badge}

{review}

---
Reviewed by Gemini 1.5 Flash via Google AI Studio (Free Tier)
"""
event="APPROVE" if (verdict=="APPROVE" and test_passed) else "COMMENT"
pr.create_review(body=body,event=event)
print(f"Review posted: {verdict}")
