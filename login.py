import os
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

load_dotenv()

# Gateway authentication
GATE_USERNAME = os.getenv("MYDOT_GATE_USERNAME")
GATE_PASSWORD = os.getenv("MYDOT_GATE_PASSWORD")

# Dashboard authentication
USERNAME = os.getenv("MYDOT_USERNAME")
PASSWORD = os.getenv("MYDOT_PASSWORD")

LOGIN_URL = (
    "https://api.mydot.one/mydot/cockpit/login/"
    "?next=/mydot/cockpit/"
)
DASHBOARD_URL = "https://api.mydot.one/mydot/cockpit/support/supportconversation/"


with sync_playwright() as p:

    browser = p.chromium.launch(headless=False)

    # Handle the first authentication layer
    context = browser.new_context(
        http_credentials={
            "username": GATE_USERNAME,
            "password": GATE_PASSWORD
        }
    )

    page = context.new_page()

    print("[+] Opening MyDot...")

    page.goto(LOGIN_URL)

    print("[+] Gateway authentication handled!")

    # Handle Django login
    login_form = page.locator("#login-form")

    print("[+] Entering MyDot credentials...")

    login_form.locator(
        'input[name="username"]'
    ).fill(USERNAME)

    login_form.locator(
        'input[name="password"]'
    ).fill(PASSWORD)

    print("[+] Submitting login form...")

    login_form.locator(
        'input[name="password"]'
    ).press("Enter")

    page.wait_for_timeout(8000)

    if page.locator("#login-form").count() == 0:

        print("[SUCCESS] Logged into MyDot!")

        print("[+] Opening support conversations...")

        page.goto(DASHBOARD_URL)

        page.wait_for_load_state("networkidle")

        print("[SUCCESS] Support conversations loaded!")
        print("[+] Current URL:", page.url)

    # Save authenticated session
        context.storage_state(
        path="mydot_session.json"
    )

        print("[+] Session saved!")

    else:

        print("[FAILED] Django login unsuccessful.")
        print(page.locator("body").inner_text()[:1500])