# Deployment Guide

## Option A — Streamlit Community Cloud
1. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with an account you are allowed to use.
2. Select **Create app** and connect this public GitHub repository.
3. Select repository `krakenslayer1/excel-automation-pro`, branch `main`, and main file path `app.py`. The repository owner must authorize Streamlit's GitHub access.
4. Deploy. The platform installs packages from `requirements.txt`.
5. The app starts in **Try the built-in demo** mode. Generate a report and verify both Excel and PDF downloads before sharing the URL.

Availability, account eligibility, and service terms vary by country and may change. Do not use a false location or identity to bypass restrictions. I cannot complete the final OAuth authorization or create the hosted app without your account-level action.

## Option B — Run in Google Colab
Open [Excel_Automation_Pro_Colab.ipynb](Excel_Automation_Pro_Colab.ipynb) in Colab, run all cells, and upload the source files.

## Option C — Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Pre-launch checklist
- Test with representative client files, including large and malformed files.
- Confirm date interpretation and currency label with the client.
- Remember: selecting a currency labels the report; it does not convert values or query exchange rates.
- Validate totals against the client's source system.
- Do not upload sensitive files to a public demo or untrusted hosting environment.
- Set an upload-size limit appropriate for the hosting plan before accepting large files.
