# Telegram Contacts to CSV Converter and Cleaner

This Python script parses an exported **Telegram contacts HTML file** (`contacts.html`), extracts the Name and Phone Number for each contact, standardizes Malaysian phone numbers, performs data cleaning, and saves the final output to a clean **CSV file** (`telegram_contacts.csv`).

## 🚀 Features

* **HTML Parsing:** Safely extracts Name and Phone Number from the specific structure of a Telegram data export HTML file.
* **Malaysian Number Standardization:** Converts various Malaysian phone formats (e.g., `012...`, `12...`, `3...`) into the international **E.164 format** (`+6012...`).
* **International Number Preservation:** Cleans and retains non-Malaysian international numbers (e.g., `+44...`, `0049...`).
* **Data Cleaning:**
    * Removes "Deleted Account" entries.
    * Removes duplicate contacts based on the Phone Number.
    * Handles contacts with the same name by appending their unique phone number to the name for differentiation.
* **CSV Output:** Exports the cleaned data with columns `Name`, `Type` (set to 'Mobile'), and `PhoneNo`.

---

## 🛠️ Requirements

The script requires **Python 3.x** and the following libraries:

* `pandas`
* `beautifulsoup4`
* `re` (Standard library, no installation needed)

### Installation

You can install the necessary dependencies using pip:

```bash
pip install pandas beautifulsoup4
