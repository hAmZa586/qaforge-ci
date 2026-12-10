import base64, json, os, urllib.request
e = os.environ
body = {"fields": {"project": {"key": e["JIRA_PROJECT"]}, "issuetype": {"name": "Bug"},
  "summary": f"[CI] QA pipeline failed on {e['COMMIT'][:7]}",
  "labels": ["qaforge", "automation"],
  "description": f"Automated QA pipeline failure.\nRun: {e['RUN_URL']}\nCommit: {e['COMMIT']}\nOpen the run for Newman, Playwright, JMeter and Appium reports."}}
auth = base64.b64encode(f"{e['JIRA_USER']}:{e['JIRA_TOKEN']}".encode()).decode()
r = urllib.request.Request(f"{e['JIRA_URL']}/rest/api/2/issue", json.dumps(body).encode(),
  {"Content-Type": "application/json", "Authorization": f"Basic {auth}"})
print(urllib.request.urlopen(r).read().decode())
