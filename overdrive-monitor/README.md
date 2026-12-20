# Updated Overdrive 2027 monitor
Replace `overdrive-monitor/monitor.py` and `.github/workflows/overdrive-monitor.yml` in `anthonynishat25/HotwheelsAutomation` with the matching files in this archive. Keep existing GitHub Actions secrets.

This version monitors the official Mattel landing page for visible 2027 mentions. It emails when the 2027 text first appears or changes; it does NOT assert that checkout is available. It records a GitHub issue for each unique text signal to avoid repeats. It does not send an initial email if the page only says 2026.

Run manually in Actions and inspect logs. If it says 'no visible 2027 mention', this is expected. A green run alone does not prove notifications work; test SMTP separately if needed. The monitoring depends on Mattel's HTML and can miss content rendered only by JavaScript or behind login. GitHub scheduled runs can be delayed or skipped.
