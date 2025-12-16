import pandas as pd
import requests
from bs4 import BeautifulSoup
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# ---------- CONFIG ----------
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHEET_NAME = "AI Startup Lead Scoring Output"

INPUT_CSV = os.path.join(BASE_DIR, "data", "input_companies.csv")
SERVICE_ACCOUNT_FILE = os.path.join(BASE_DIR, "service_account.json")
# ----------------------------

def scrape_website(url):
    try:
        r = requests.get(url, timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")

        title = soup.title.text.strip() if soup.title else ""
        meta = soup.find("meta", attrs={"name": "description"})
        description = meta["content"] if meta else ""

        return title, description
    except Exception:
        return "", ""

def score_company(description):
    if len(description) > 150:
        return 85
    elif len(description) > 50:
        return 65
    else:
        return 40

def write_to_google_sheet(rows):
    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive"
    ]

    creds = ServiceAccountCredentials.from_json_keyfile_name(
        SERVICE_ACCOUNT_FILE, scope
    )
    client = gspread.authorize(creds)

    sheet = client.open(SHEET_NAME).sheet1
    sheet.clear()

    headers = list(rows[0].keys())
    sheet.append_row(headers)

    for row in rows:
        sheet.append_row(list(row.values()))

def main():
    df = pd.read_csv(INPUT_CSV)
    output = []

    for _, row in df.iterrows():
        title, description = scrape_website(row["website"])
        score = score_company(description)

        output.append({
            "Company": row["company_name"],
            "Website": row["website"],
            "Page Title": title,
            "Description": description,
            "Lead Score": score
        })

    write_to_google_sheet(output)
    print("✅ Pipeline completed successfully")

if __name__ == "__main__":
    main()
