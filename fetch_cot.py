import requests
import pandas as pd
import zipfile
import io
import datetime
import json
import os

def fetch_financial_cot_data(start_year=2010, end_year=None):
    if end_year is None:
        end_year = datetime.datetime.now().year

    base_url = "https://www.cftc.gov/files/dea/history/fut_fin_txt_{}.zip"
    
    all_data = []

    print(f"Fetching Financial COT data from {start_year} to {end_year}...")

    for year in range(start_year, end_year + 1):
        url = base_url.format(year)
        print(f"Downloading {year}: {url}")
        
        try:
            response = requests.get(url, timeout=30)
            if response.status_code == 200:
                with zipfile.ZipFile(io.BytesIO(response.content)) as z:
                    # Find the text file inside
                    text_files = [f for f in z.namelist() if f.lower().endswith('.txt')]
                    if not text_files:
                        print(f"No .txt file found in zip for {year}")
                        continue
                    
                    file_name = text_files[0]
                    with z.open(file_name) as f:
                        # CFTC text files are usually comma separated
                        df = pd.read_csv(f, low_memory=False)
                        # Strip whitespace from columns immediately to ensure alignment during concat
                        df.columns = df.columns.str.strip()
                        print(f"Year {year}: Loaded {len(df)} rows. Cols: {df.shape[1]}")
                        all_data.append(df)
            else:
                print(f"Failed to download {year}: Status {response.status_code}")
        except Exception as e:
            print(f"Error processing {year}: {e}")

    if not all_data:
        print("No data fetched.")
        return

    print("Concatenating data...")
    full_df = pd.concat(all_data, ignore_index=True)

    # Clean up column names (strip whitespace)
    full_df.columns = full_df.columns.str.strip()

    # Identify the 'Market' column. usually "Market_and_Exchange_Names"
    market_col = [c for c in full_df.columns if "Market" in c and "Name" in c]
    if not market_col:
        print("Could not identify Market Name column. Columns found:", full_df.columns)
        return
    market_col = market_col[0]

    # Normalize Market Names to fix duplicates (e.g. trailing spaces)
    full_df[market_col] = full_df[market_col].astype(str).str.strip()

    # Identify Date column. usually "Report_Date_as_MM_DD_YYYY"
    date_col = [c for c in full_df.columns if "Date" in c and "Report" in c]
    if not date_col:
        print("Could not identify Date column. Columns found:", full_df.columns)
        return
    date_col = date_col[0]

    # Convert date to datetime string YYYY-MM-DD
    full_df[date_col] = pd.to_datetime(full_df[date_col]).dt.strftime('%Y-%m-%d')
    
    # Sort by Date
    full_df = full_df.sort_values(by=date_col)

    # Group by Market Name
    grouped = full_df.groupby(market_col)
    
    print("\n--- DEBUG: Market Names matching 'EURO' ---")
    unique_mkts = full_df[market_col].astype(str).unique()
    for m in unique_mkts:
        if "EURO" in m.upper():
            print(f"'{m}'")
    print("-------------------------------------------\n")

    output_structure = {}

    print("Structuring JSON...")
    for name, group in grouped:
        # Convert the group to a list of records (tables)
        clean_name = str(name).strip()
        
        # Convert to records
        records = group.to_dict(orient='records')
        output_structure[clean_name] = records

    output_file = "financial_cot.json"
    print(f"Saving to {output_file}...")
    with open(output_file, 'w') as f:
        json.dump(output_structure, f, indent=2)
    
    print("Done.")

if __name__ == "__main__":
    # Fetch data starting from 2010 to current year by default
    fetch_financial_cot_data(start_year=2010)
