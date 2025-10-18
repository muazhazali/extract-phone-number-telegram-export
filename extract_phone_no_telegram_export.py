#
# --- Python Script Summary: Telegram Contacts HTML to CSV Converter and Cleaner ---
#
# This script is designed to process an exported contacts file (assumed to be from Telegram's data export, 
# typically named 'contacts.html'). It uses the 'BeautifulSoup' library to parse the HTML structure 
# and 'pandas' to manage and clean the data before saving it to a CSV file.
#
# Key Functions & Steps:
# 1. Configuration: Defines input (HTML_INPUT_FILE) and output (CSV_OUTPUT_FILE) paths.
# 2. convert_telegram_contacts_to_dataframe: Reads the specified HTML file, extracts the contact 
#    'Name' (div class='name bold') and 'PhoneNo' (div class='details_entry details'), and 
#    stores them in a Pandas DataFrame with columns 'Name', 'Type' (set to 'Mobile'), and 'PhoneNo'.
# 3. standardize_malaysian_number: A crucial cleaning function that attempts to standardize phone numbers:
#    - Converts Malaysian domestic formats (e.g., '012...') to the E.164 international format ('+6012...').
#    - Preserves existing, properly formatted international numbers (e.g., '+44...', '0044...').
#    - Cleans up non-digit characters (spaces, dashes, etc.) in all numbers.
# 4. Data Cleaning/Manipulation: 
#    - Applies the standardization function to the entire 'PhoneNo' column.
#    - Filters out entries with the 'Deleted Account' name.
#    - Removes duplicate contacts based on 'PhoneNo', keeping the first entry.
#    - Differentiates contacts with the same 'Name' by appending their unique 'PhoneNo' to the name.
# 5. save_dataframe_to_csv: Exports the final, cleaned DataFrame to the configured CSV_OUTPUT_FILE.
#
# Dependencies: pandas, beautifulsoup4 (bs4), re, os, csv.
#
import csv
from bs4 import BeautifulSoup
import os
import pandas as pd
import re # Import the regular expression library

# --- Configuration ---
# Assuming contacts.html is either in the current directory or the 'lists' subdirectory.
# Adjust the path below if your file is in a different location.
HTML_INPUT_FILE = 'contacts.html' 
CSV_OUTPUT_FILE = 'telegram_contacts.csv'
# --- End Configuration ---

def convert_telegram_contacts_to_dataframe(html_path):
    """
    Parses a Telegram contacts HTML export file, extracts Name and Phone Number,
    and returns the data as a Pandas DataFrame.
    """
    try:
        # Read the HTML file content
        with open(html_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
    except FileNotFoundError:
        print(f"Error: HTML file not found at '{html_path}'. Please check the file path.")
        return pd.DataFrame() # Return empty DataFrame on failure

    # Use BeautifulSoup to parse the HTML
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Target all contact entries (div class="entry clearfix")
    contact_items = soup.find_all('div', class_='entry clearfix')
    
    if not contact_items:
        print("Error: Could not find any contact entries with class 'entry clearfix'. The HTML structure may have changed.")
        return pd.DataFrame()

    contacts_data = []

    # Extract Name and Phone Number from each entry
    for item in contact_items:
        # Name is stored in <div class="name bold">
        name_element = item.find('div', class_='name bold')
        # Phone Number is stored in <div class="details_entry details">
        phone_element = item.find('div', class_='details_entry details')
        
        name = name_element.get_text(strip=True) if name_element else "N/A"
        phone = phone_element.get_text(strip=True) if phone_element else "N/A"
        
        # Clean up potential extra characters, emojis, or spaces
        name = name.strip().replace('\n', ' ')
        phone = phone.strip().replace('\n', ' ')
        
        # Using custom headers as requested
        contacts_data.append({
            'Name': name,
            'Type': 'Mobile',
            'PhoneNo': phone,
        })

    # Convert the list of dictionaries into a Pandas DataFrame
    df = pd.DataFrame(contacts_data)
    
    print(f"Extracted {len(df)} raw contacts into DataFrame.")
    return df

def standardize_malaysian_number(phone_number):
    """
    Standardizes Malaysian phone numbers to the +60XXXXXXXXXX format, 
    but keeps non-Malaysian international numbers intact after cleaning spaces/dashes.
    """
    # Remove all non-digit characters and spaces (except the initial '+')
    cleaned_number = re.sub(r'[^\d\+]', '', phone_number)
    
    # Check for short or non-standard numbers
    if len(cleaned_number) < 5:
        return phone_number

    # --- INTERNATIONAL FORMAT HANDLING ---

    # 1. Already starts with a proper international prefix (+XXX...)
    if cleaned_number.startswith('+'):
        # Remove any non-digits *after* the plus sign for final cleaning
        digits = re.sub(r'\D', '', cleaned_number)
        return f'+{digits}'
    
    # 2. Starts with international access code (00XXX...)
    if cleaned_number.startswith('00'):
        # Remove the '00' international access code and replace with '+'
        digits = cleaned_number[2:]
        return f'+{digits}'
    
    # --- MALAYSIAN DOMESTIC HANDLING ---
    # Only process if it's not already an international number

    # Clean non-digit characters from potential domestic number
    digits = re.sub(r'\D', '', phone_number) 

    if digits.startswith('60'):
        # Already starts with country code '60', just prepend '+'
        # This covers correctly formatted '0060' numbers that passed step 2 and became '60'
        # and correctly formatted raw '+60' numbers that passed step 1 and became '60'
        pass
    elif digits.startswith('0'):
        # Domestic format '012...' or '03...' -> convert to '6012...' or '603...'
        digits = '60' + digits[1:]
    elif digits.startswith('1'):
        # Domestic mobile format '12...' (missing the leading '0') -> prepend '60'
        digits = '60' + digits
    elif digits.startswith('3') and len(digits) >= 8:
        # Malaysian landline format '3XX...' (missing the leading '0') -> prepend '60'
        # This handles cases like '388825500' -> '+60388825500'
        digits = '60' + digits
    else:
        # If it doesn't match any standard pattern, return original clean string
        return phone_number

    # Final Check: Ensure number starts with +60 and meets minimum length for consistency
    if digits.startswith('60') and len(digits) >= 9:
        # Ensure that +60012... which incorrectly happens sometimes, becomes +6012...
        if digits.startswith('600'):
             digits = '60' + digits[3:] 
        return f'+{digits}'
    
    # Fallback for ambiguous short/unrecognized domestic attempts
    return phone_number

def save_dataframe_to_csv(df, csv_path):
    """Saves the DataFrame to a CSV file."""
    if not df.empty:
        # Ensure phone numbers with + are properly quoted in CSV
        df_copy = df.copy()
        df_copy['PhoneNo'] = df_copy['PhoneNo'].astype(str)
        df_copy.to_csv(csv_path, index=False, encoding='utf-8', quoting=csv.QUOTE_NONNUMERIC)
        print(f"DataFrame successfully saved to: {os.path.abspath(csv_path)}")
    else:
        print("DataFrame is empty, skipping CSV save.")


if __name__ == "__main__":
    
    # 1. Convert HTML to DataFrame
    raw_contacts_df = convert_telegram_contacts_to_dataframe(HTML_INPUT_FILE)
    
    # Create a copy for cleaning operations
    cleaned_contacts_df = raw_contacts_df.copy()

    if not raw_contacts_df.empty:
        # --- Display RAW DataFrame Head ---
        print("\n--- RAW DataFrame Head (Before Cleaning) ---\n")
        print(raw_contacts_df.head())
        print("-------------------------------------------\n")
        # --- End RAW DataFrame display ---
        
        # 2. --- Data Cleaning/Manipulation Area (Start) ---
        
        # Clean Step 1: Standardize phone numbers using the improved logic
        cleaned_contacts_df['PhoneNo'] = cleaned_contacts_df['PhoneNo'].apply(standardize_malaysian_number)
        print("Standardized Phone Numbers to +60 E.164 format while preserving existing international codes.")
        
        # Example 1: Remove contacts listed as 'Deleted Account'
        cleaned_contacts_df = cleaned_contacts_df[cleaned_contacts_df['Name'] != 'Deleted Account']
        print(f"Filtered out 'Deleted Account' entries. {len(cleaned_contacts_df)} contacts remaining.")
        
        # Example 2: Remove duplicates based on phone number (keeping the first name associated)
        cleaned_contacts_df = cleaned_contacts_df.drop_duplicates(subset=['PhoneNo'], keep='first')
        print(f"Removed duplicates by phone number. {len(cleaned_contacts_df)} unique contacts remain.")
        
        # Handle duplicate names: append phone number to original name to differentiate
        name_counts = cleaned_contacts_df['Name'].value_counts()
        duplicate_names = name_counts[name_counts > 1].index
        
        for name in duplicate_names:
            # Get all rows with this duplicate name
            mask = cleaned_contacts_df['Name'] == name
            duplicate_rows = cleaned_contacts_df[mask]
            
            # Modify names to "original_name +phone_number" format
            for idx, row in duplicate_rows.iterrows():
                phone = row['PhoneNo']
                cleaned_contacts_df.at[idx, 'Name'] = f"{name} {phone}"
        
        print(f"Modified {len(duplicate_names)} duplicate names by appending phone numbers.")
        
        # Example 3: Filter out foreign numbers that are not +60 (optional, uncomment to apply)
        # cleaned_contacts_df = cleaned_contacts_df[cleaned_contacts_df['PhoneNo'].str.startswith('+60')]
        # print(f"🌎 Filtered out non-Malaysian numbers. {len(cleaned_contacts_df)} contacts remaining.")
        
        # --- Data Cleaning/Manipulation Area (End) ---
        
        print("\n--- Cleaned DataFrame Head ---\n")
        print(cleaned_contacts_df.head())

        # 3. Save the cleaned DataFrame to CSV
        save_dataframe_to_csv(cleaned_contacts_df, CSV_OUTPUT_FILE)