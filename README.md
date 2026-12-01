# Tickets Due Response Monitor

A small Playwright script that checks a support portal's "tickets due a response" queue every morning and hands Power Automate Desktop a team message only when the queue is getting long.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-Chromium-2EAD33?logo=playwright&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![Power Automate](https://img.shields.io/badge/Power%20Automate-Desktop-0066FF?logo=powerautomate&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Built with Claude Code](https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=anthropic&logoColor=white)

<!-- showcase:banner:start -->
> 🧭 Part of **Abdul Raqeeb Khatri's portfolio**: [📂 Hub](https://github.com/Ark310/portfolio) · [🌐 Site](https://portfolio.khatris.ca) · [💼 Experience](https://github.com/Ark310/experience)
<!-- showcase:banner:end -->

## Overview

Tickets waiting on a reply from the support team piled up on busy days, and nobody noticed until the queue was large. The portal already had a saved query for "tickets due response", but someone had to remember to open it.

This script opens that query on a schedule, exports it, counts the rows and prints a message sized to the problem: nothing when the queue is short, a quick heads-up when it is getting busy, and a clear call to action when it is too long. A Power Automate Desktop flow runs it at 9 a.m., captures stdout and posts the message to the team chat. Every run is also appended to a local log, so the queue size can be tracked over time.

<!-- showcase:why-impact:start -->
## 💡 Why I Built It

Tickets waiting on a reply piled up on busy days, and nobody noticed until the queue was large.

## 📈 Impact

- The team gets a message sized to the problem every weekday morning: nothing when the queue is short, and a clear call to action when it is too long.
- 79 logged runs turned an alert into a time series of queue health (6 to 63 tickets, mean about 35).
- Output-only design (no webhook in the code) made it safe to share and easy to reuse.

`79 logged runs` · `daily 9 a.m. check`
<!-- showcase:why-impact:end -->

## Features

- **Scheduled queue check**: logs in, opens the saved query and clicks **Export**.
- **Threshold-based message**: silent below `MILD_THRESHOLD` (15), a heads-up up to `URGENT_THRESHOLD` (20), a call to action above it.
- **PAD-friendly output**: the only thing printed to stdout is the message (or an empty line), so the flow can post it as-is.
- **Timestamped snapshots**: each export is saved with a `YYYYMMDD_HHMMSS` suffix in the working folder.
- **Run log**: one line per run with timestamp, file name and `total_records`.
- **Optional exact count**: count rows where a chosen column equals a chosen value (`EXACT_COUNT_COLUMN` / `EXACT_COUNT_VALUE`).

## Tech Stack

- Python 3.10+, [Playwright](https://playwright.dev/python/) (Chromium, visible with `slow_mo` so a failed run can be watched), [pandas](https://pandas.pydata.org/)
- Microsoft Power Automate Desktop for scheduling and posting the message

## Architecture

```mermaid
flowchart LR
    PAD["Power Automate Desktop<br/>daily 09:00"] -->|Run Python script| S["tickets_due_monitor.py"]
    S -->|Playwright login + Export| P["Support portal<br/>tickets-due-response query"]
    P -->|CSV| S
    S -->|append| L[("working folder<br/>CSV snapshots + run log")]
    S -->|stdout message| PAD
    PAD -->|post if not empty| T["Team chat"]
```

## Getting Started

```bash
git clone https://github.com/Ark310/tickets-due-response-monitor.git
cd tickets-due-response-monitor
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
python tickets_due_monitor.py
```

### Schedule it with Power Automate Desktop

1. Create a flow with a **Run DOS command** (or **Run Python script**) action that runs `python tickets_due_monitor.py`.
2. Store the command output in a variable.
3. If the variable is not empty, post it with a Teams (or email) action.
4. Trigger the flow on a daily schedule.

## Configuration

Edit the block at the top of `tickets_due_monitor.py`:

```python
LOGIN_URL   = "YOUR_TICKET_SYSTEM_URL/dashboard"
REPORT_URL  = "YOUR_TICKET_SYSTEM_URL/bugs?qu_id=YOUR_QUEUE_ID"
USERNAME    = "YOUR_USERNAME_HERE"
PASSWORD    = "samplepassword"
WORKING_DIR = r"YOUR_WORKING_DIRECTORY\logs"

MILD_THRESHOLD   = 15   # at or above: heads-up
URGENT_THRESHOLD = 20   # above: call to action
```

The selectors (`#username`, `#password`, `button.submit-button`, `app-bugs-list`, the *Export* button) are constants below the thresholds. Don't commit real credentials. Keep them in a local copy or move them to environment variables.

## Project Journey

| Date | What happened |
|---|---|
| before 2026-01-29 | An earlier version posted straight to a Teams webhook (not preserved). |
| 2026-01-29 | `script_v2`: the webhook was dropped in favour of printing the message for Power Automate Desktop. PAD owned the schedule and the posting, the script only measured. First commit in this repo. 12 test runs that day. |
| Jan–Jun 2026 | In daily use: **79 logged runs** from 2026-01-29 to 2026-06-23, most at 09:10 each weekday. The queue ranged from 6 to 63 tickets (mean about 35). |
| 2026-05-26 | Portfolio pass: thresholds pulled out into `MILD_THRESHOLD` / `URGENT_THRESHOLD`, config turned into placeholders, bare `except` narrowed, `requirements.txt`. |
| 2026-09 | v3 rebuild: dated history, README with the real usage numbers. |

**Lessons:** keeping the script output-only (no webhook URL, no posting logic) made it easy to reuse and safe to share. The run log turned an alert into a small time series of queue health.

History note: this folder was never under git. The dated commits were rebuilt from file modification times. The portal host, service account and local paths were replaced with placeholders. The CSV snapshots and the run log hold real ticket data and are not included; only the aggregate counts above are quoted.

## 🤖 Built with AI

- **Original script (Jan 2026):** written with ChatGPT (the docstring is a change list: "MODIFIED FOR: … NO Teams webhook"). ChatGPT conversation logs were not kept, so there are no session counts.
- **Claude Code (May–June 2026 portfolio pass):** threshold refactor and placeholder config for the first public version.
- **Claude Code (September 2026):** rebuilt the dated history, sanitized it (scan: clean), took the usage figures from the run log, and wrote this README.
- **Commits:** 4, each with a `Co-Authored-By: Claude` trailer. **Tests:** none (needs a live portal). `python -m py_compile` passes.

## License

MIT, see [LICENSE](LICENSE).

<!-- showcase:footer:start -->
---

<p align="center"><a href="https://github.com/Ark310/portfolio">← Back to the portfolio hub</a> · <a href="https://portfolio.khatris.ca">Interactive site</a> · <a href="https://github.com/Ark310/experience">Experience</a></p>

**Related projects:** [Report Downloader](https://github.com/Ark310/report-downloader) · [Incident Report Scraper](https://github.com/Ark310/incident-report-scraper) · [Portal Account De-Activator](https://github.com/Ark310/portal-account-deactivator)
<!-- showcase:footer:end -->

## Author

**Abdul Raqeeb Khatri** · [GitHub @Ark310](https://github.com/Ark310)
