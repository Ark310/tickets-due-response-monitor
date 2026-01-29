"""
PAD-ready report downloader + processor (Playwright)
MODIFIED FOR:
- Custom working folder (no default Downloads)
- Timestamped filename with seconds
- Same logging style (local file log)
- NO Teams webhook
- Prints message for Power Automate Desktop to capture
"""

from playwright.sync_api import sync_playwright
import os
import time
from datetime import datetime
import pandas as pd

# =====================
# CONFIG — EDIT THESE
# =====================
LOGIN_URL = "https://portal.contoso.example/dashboard"          # <-- EDIT
REPORT_URL = "https://portal.contoso.example/bugs?qu_id=16"         # <-- EDIT
USERNAME = "YOUR_USERNAME_HERE"           # <-- EDIT
PASSWORD = "samplepassword"           # <-- EDIT

# ✅ CUSTOM WORKING FOLDER (CSV + LOGS STORED HERE)
WORKING_DIR = r"C:\path\to\tickets-due-monitor\logs"   # <-- EDIT PATH IF NEEDED

TIMEOUT = 60_000  # ms

# =====================
# SELECTORS — EDIT IF SITE CHANGES
# =====================
USERNAME_INPUT = "#username"
PASSWORD_INPUT = "#password"
LOGIN_BUTTON = "button.submit-button"
REPORT_CONTAINER = "app-bugs-list"
EXPORT_BUTTON = "button:has(span:text('Export'))"

# =====================
# OPTIONAL EXACT COUNT FILTER
# =====================
EXACT_COUNT_COLUMN = ""   # optional
EXACT_COUNT_VALUE = ""    # optional


# =====================
# HELPERS
# =====================
def ensure_working_dir():
    if not os.path.exists(WORKING_DIR):
        os.makedirs(WORKING_DIR)

def ts_second():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def ts_filename():
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def load_report(file_path):
    if file_path.lower().endswith(".csv"):
        return pd.read_csv(file_path)
    if file_path.lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(file_path)
    raise ValueError("Unsupported file type")

def append_local_log(line):
    log_path = os.path.join(WORKING_DIR, "daily_ticket_updates_log.txt")
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def compute_exact_count(df):
    if not EXACT_COUNT_COLUMN or not EXACT_COUNT_VALUE:
        return None
    if EXACT_COUNT_COLUMN not in df.columns:
        raise KeyError(f"Column not found: {EXACT_COUNT_COLUMN}")
    series = df[EXACT_COUNT_COLUMN].astype(str).str.strip()
    return int((series == EXACT_COUNT_VALUE).sum())


# =====================
# MAIN
# =====================
ensure_working_dir()

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, slow_mo=120)

    context = browser.new_context(
        accept_downloads=True,
        viewport={"width": 1400, "height": 900}
    )

    page = context.new_page()
    page.set_default_timeout(TIMEOUT)

    # -------------------------
    # LOGIN
    # -------------------------
    page.goto(LOGIN_URL, wait_until="domcontentloaded")
    page.wait_for_timeout(1500)

    page.fill(USERNAME_INPUT, USERNAME)
    page.fill(PASSWORD_INPUT, PASSWORD)
    page.click(LOGIN_BUTTON)

    try:
        page.wait_for_load_state("networkidle", timeout=TIMEOUT)
    except:
        pass

    # -------------------------
    # REPORT PAGE
    # -------------------------
    page.goto(REPORT_URL, wait_until="domcontentloaded")
    page.wait_for_selector(REPORT_CONTAINER, timeout=TIMEOUT)
    page.wait_for_timeout(2000)

    # -------------------------
    # DOWNLOAD EXPORT
    # -------------------------
    page.wait_for_selector(EXPORT_BUTTON, timeout=TIMEOUT)

    run_ts_display = ts_second()
    run_ts_file = ts_filename()

    with page.expect_download(timeout=TIMEOUT) as download_info:
        page.click(EXPORT_BUTTON)

    download = download_info.value

    suggested = download.suggested_filename
    base, ext = os.path.splitext(suggested)

    timestamped_name = f"{base}_{run_ts_file}{ext}"
    file_path = os.path.join(WORKING_DIR, timestamped_name)

    download.save_as(file_path)

    # -------------------------
    # PROCESS
    # -------------------------
    df = load_report(file_path)
    total_records = int(len(df))
    exact_count = compute_exact_count(df)

    # -------------------------
    # MESSAGE DECISION LOGIC (PAD OUTPUT)
    # -------------------------
    pad_message = ""

    if total_records < 15:
        pad_message = ""

    elif 15 <= total_records <= 20:
        pad_message = (
            f"Hi team, quick update, the tickets due response queue is currently at {total_records}."
        )

    else:
        pad_message = (
            f"Hi team, the tickets due response queue is currently at {total_records}. "
            f"Please set aside some time to work on the queue. We want to aim to keep this number as low as possible"
        )

    # ✅ THIS IS WHAT PAD WILL CAPTURE
    print(pad_message)

    # -------------------------
    # LOG (same style, timestamp with seconds recorded)
    # -------------------------
    log_line = (
        f"{ts_second()} | run={run_ts_display} | file={timestamped_name} | "
        f"total_records={total_records}"
    )

    if exact_count is not None:
        log_line += f" | exact_count={exact_count}"

    append_local_log(log_line)

    time.sleep(3)
    browser.close()
    
