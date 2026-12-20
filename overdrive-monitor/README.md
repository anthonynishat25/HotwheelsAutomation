# Installation for anthonynishat25/HotwheelsAutomation
1. Replace `overdrive-monitor/monitor.py` and `.github/workflows/overdrive-monitor.yml`.
2. Add `.github/workflows/overdrive-health.yml`.
3. Keep existing Actions secrets `GMAIL_ADDRESS` and `GMAIL_APP_PASSWORD`.
4. Commit on default branch. Actions > Overdrive email test and daily health > Run workflow > select `test`.
5. Confirm the TEST email at anthonynishat@gmail.com (including spam). Then manually select `health` to verify Mattel page fetch plus email.
6. Daily health check runs at 16:17 UTC (8:17 AM PST / 9:17 AM PDT) if GitHub schedule fires. It only proves that day's page fetch and email, not all five-minute runs.
7. Main monitor still checks every five minutes best-effort and emails on visible 2027 text changes. No email claims confirmed enrollment.

Note: If a GitHub issue cannot be created after an alert, duplicates are possible. Scheduled workflows may be delayed or skipped. Never commit app passwords.
