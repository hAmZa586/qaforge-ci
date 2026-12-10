#!/usr/bin/env python3
"""PageSpeed Insights gate.  Usage: psi.py <url> <min_score> <mobile|desktop>"""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error

url, min_score, strategy = sys.argv[1], int(sys.argv[2]), sys.argv[3]
key = os.environ.get("PSI_API_KEY", "").strip()
if not key:
    print("::warning::PSI_API_KEY secret is not set - requests will be rate limited (429)")

params = {"url": url, "strategy": strategy, "category": "performance"}
if key:
    params["key"] = key
api = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed?" + urllib.parse.urlencode(params)

data = None
for attempt in range(1, 4):
    try:
        with urllib.request.urlopen(api, timeout=120) as r:
            data = json.load(r)
        break
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")[:300]
        print(f"Attempt {attempt}: HTTP {e.code}: {body}")
        if e.code in (429, 500, 502, 503) and attempt < 3:
            time.sleep(30 * attempt); continue
        print(f"::warning::PageSpeed API unavailable (HTTP {e.code}) - skipping gate")
        sys.exit(0)
    except Exception as e:
        print(f"::warning::PageSpeed request failed ({e}) - skipping gate")
        sys.exit(0)

os.makedirs("reports", exist_ok=True)
with open(f"reports/psi-{strategy}.json", "w") as f:
    json.dump(data, f, indent=2)

score = round(data["lighthouseResult"]["categories"]["performance"]["score"] * 100)
print(f"{strategy} performance score: {score} (minimum {min_score})")
with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a") as s:
    s.write(f"### PageSpeed {strategy}: **{score}** (min {min_score})\n")
if score < min_score:
    print(f"::error::PageSpeed {strategy} score {score} is below {min_score}")
    sys.exit(1)
