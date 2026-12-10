"""PageSpeed Insights check: scores, Core Web Vitals, ranked fixes, CI gate.
usage: python3 scripts/psi.py URL [min_perf=80] [strategy=mobile]   env: PSI_API_KEY (optional)"""
import json, os, sys, urllib.parse, urllib.request

FIX = {
 "render-blocking-resources": "Inline critical CSS, defer or async non-critical JS and CSS.",
 "unused-javascript": "Code-split, tree-shake, lazy-load routes and third-party scripts.",
 "unused-css-rules": "Purge unused CSS (PurgeCSS), split per page.",
 "uses-optimized-images": "Compress images (mozjpeg, oxipng) at quality 75-85.",
 "modern-image-formats": "Serve WebP or AVIF with a fallback.",
 "uses-responsive-images": "Use srcset and sizes so mobiles do not download desktop images.",
 "offscreen-images": "Add loading=lazy to below-the-fold images.",
 "unminified-javascript": "Minify JS in the build (esbuild, terser).",
 "unminified-css": "Minify CSS in the build.",
 "uses-text-compression": "Enable Brotli or gzip on the server or CDN.",
 "server-response-time": "Cut TTFB: cache, CDN, faster DB queries, keep-alive.",
 "uses-long-cache-ttl": "Set Cache-Control max-age=31536000, immutable on hashed assets.",
 "total-byte-weight": "Reduce page weight: trim bundles, compress media, drop unused libs.",
 "dom-size": "Reduce DOM nodes, virtualize long lists.",
 "largest-contentful-paint-element": "Preload the LCP image or font and set fetchpriority=high.",
 "layout-shift-elements": "Set width and height on images and embeds, reserve space for ads.",
 "third-party-summary": "Defer or remove heavy third-party tags, load after interaction.",
 "bootup-time": "Reduce main-thread JS, split long tasks, use web workers.",
 "mainthread-work-breakdown": "Break up long tasks, reduce style and layout cost.",
 "font-display": "Use font-display: swap and preload key fonts.",
 "redirects": "Remove redirect chains, link straight to the final URL.",
 "efficient-animated-content": "Replace GIFs with MP4 or WebM video.",
 "uses-rel-preconnect": "Add rel=preconnect for critical third-party origins.",
}
url = sys.argv[1]
min_perf = int(sys.argv[2]) if len(sys.argv) > 2 else 80
strategy = sys.argv[3] if len(sys.argv) > 3 else "mobile"
q = [("url", url), ("strategy", strategy)] + [("category", c) for c in ("performance", "accessibility", "best-practices", "seo")]
if os.environ.get("PSI_API_KEY"):
    q.append(("key", os.environ["PSI_API_KEY"]))
api = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed?" + urllib.parse.urlencode(q)
if os.environ.get("PSI_FILE"):                       # offline test
    d = json.load(open(os.environ["PSI_FILE"]))
else:
    import time, urllib.error
    d = None
    for wait in (0, 20, 45):
        time.sleep(wait)
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(api), timeout=120)); break
        except urllib.error.HTTPError as e:
            err = f"HTTP {e.code}: {e.read().decode()[:300]}"
            if e.code not in (429, 500, 502, 503): break
        except Exception as e:
            err = str(e)
    if d is None:
        msg = f"PageSpeed API unavailable ({err}). Add a free PSI_API_KEY secret to avoid quota limits."
        print(f"::warning::{msg}"); os.makedirs("reports", exist_ok=True)
        open("reports/pagespeed.md", "w").write(msg); sys.exit(0)   # infra problem, not a perf failure
lh = d["lighthouseResult"]; a = lh["audits"]
sc = {k: round(v["score"] * 100) for k, v in lh["categories"].items() if v["score"] is not None}
vit = {"First Contentful Paint": "first-contentful-paint", "Largest Contentful Paint": "largest-contentful-paint",
       "Total Blocking Time": "total-blocking-time", "Cumulative Layout Shift": "cumulative-layout-shift", "Speed Index": "speed-index"}
good = {"first-contentful-paint": 1800, "largest-contentful-paint": 2500, "total-blocking-time": 200,
        "cumulative-layout-shift": 0.1, "speed-index": 3400}
out = [f"## PageSpeed ({strategy}) for {url}", "", "| Category | Score |", "|---|---|"]
out += [f"| {k} | {v} {'OK' if v >= 90 else 'WARN' if v >= 50 else 'FAIL'} |" for k, v in sc.items()]
out += ["", "| Metric | Value | Target |", "|---|---|---|"]
for n, i in vit.items():
    x = a[i]["numericValue"]
    out.append(f"| {n} | {x:.2f} | {good[i]} {'OK' if x <= good[i] else 'SLOW'} |")
fe = d.get("loadingExperience", {}).get("overall_category")
if fe: out += ["", f"Real-user (CrUX) verdict: **{fe}**"]
opps = []
for i, x in a.items():
    if x.get("score") is not None and x["score"] < 0.9 and x.get("details", {}).get("type") in ("opportunity", "table", "list", "criticalrequestchain"):
        save = x.get("details", {}).get("overallSavingsMs") or 0
        if i in FIX: opps.append((save, i, x["title"]))
opps.sort(reverse=True)
out += ["", "### Improvements (ranked by time saved)"]
out += [f"{n}. **{t}**{f' (about {s/1000:.1f}s)' if s else ''}: {FIX[i]}" for n, (s, i, t) in enumerate(opps[:8], 1)] or ["No significant opportunities found."]
rep = "\n".join(out); print(rep)
os.makedirs("reports", exist_ok=True); open("reports/pagespeed.md", "w").write(rep)
if os.environ.get("GITHUB_STEP_SUMMARY"): open(os.environ["GITHUB_STEP_SUMMARY"], "a").write(rep + "\n")
sys.exit(0 if sc.get("performance", 0) >= min_perf else 1)
