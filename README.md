# QAForge CI: full-stack SQA pipeline on free targets

| Layer | Tool | Free target |
|---|---|---|
| API | Postman + Newman | restful-booker.herokuapp.com |
| UI / E2E / a11y | Playwright + axe | saucedemo.com |
| Performance | JMeter + SLA gate | restful-booker (p95 under 800 ms, errors under 1%) |
| Security | OWASP ZAP baseline | saucedemo.com |
| Web quality | Lighthouse CI | saucedemo.com |
| Page speed | Google PageSpeed Insights API, ranked fixes in the run summary | saucedemo.com |
| Edge cases | Playwright `@edge` and Postman `Edge:` requests | both |
| Mobile | Appium + Android emulator | Android Settings app (no APK needed) |
| Defects | Jira REST API | auto-ticket on main failure |
| Reporting | Artifacts + GitHub Pages | HTML reports |

## Setup
1. Create a GitHub repo and push this folder.
2. Settings > Pages > Source: GitHub Actions.
3. Add secrets for Jira: `JIRA_URL` (https://yoursite.atlassian.net), `JIRA_USER`, `JIRA_TOKEN`, `JIRA_PROJECT`.
4. Push. The pipeline runs on every push and PR, and nightly at 02:00 UTC.

## Run locally
    npm ci && npx playwright install && npx playwright test
    newman run postman/restful-booker.postman_collection.json
    jmeter -n -t jmeter/booking-load.jmx -l r.jtl && python3 scripts/sla_gate.py r.jtl 800 1.0

## Swap in your own app
Change `baseUrl` in the Postman collection, `baseURL` in `playwright.config.ts`, the host in the JMX, and the ZAP/Lighthouse URLs in `qa.yml`.
Only test targets you own or that explicitly allow testing. Public demo sites can be slow or down, so rerun before filing a bug.

## Page speed
`python3 scripts/psi.py https://your.site 80 mobile` prints scores, Core Web Vitals and ranked fixes. Optional secret `PSI_API_KEY` (free, Google Cloud console, enable PageSpeed Insights API) avoids rate limits.
Run only edge cases: `npx playwright test --grep @edge`.
