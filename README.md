# Financial COT Data Fetcher

A Python utility aimed at traders and analysts to automatically fetch, aggregate, and structure historical **Commitments of Traders (COT)** data for Financial Futures from the U.S. Commodity Futures Trading Commission (CFTC).

## Overview

This script automates the retrieval of "Traders in Financial Futures; Futures Only Reports" directly from the [CFTC historical archives](https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalCompressed/index.htm). It processes raw annual files into a unified, market-centric JSON structure ready for backtesting, quantitative analysis, or charting.

## Features

- **Automated Retrieval**: Downloads annual historical data (defaulting from 2010 to the current year).
- **Smart Parsing**: Handles CFTC's ZIP archives and extracts the relevant CSV datasets on the fly.
- **Data Standardization**:
  - Normalizes date formats to `YYYY-MM-DD`.
  - Cleans column names for consistency.
- **Structured Output**: Aggregates data by **Market Name** (e.g., "10-YEAR U.S. TREASURY NOTES"), enabling easy access to time-series data for specific assets.
- **JSON Export**: Export results to `financial_cot.json` for lightweight and portable usage.

## Setup

1.  **Prerequisites**: Ensure you have Python 3.8+ installed.
2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
    *Dependencies include `pandas` for data manipulation and `requests` for fetching files.*

## Usage

Run the script to fetch data from 2010 to the current year:

```bash
python fetch_cot.py
```

*Note: You can modify the `start_year` variable inside `fetch_cot.py` if you require data going further back.*

## Output

The script generates `financial_cot.json`. The root object keys are the **Market Names**. Each market contains a list of historical records sorted by date.

```json
{
  "1-MONTH SOFR - CHICAGO MERCANTILE EXCHANGE": [
    {
      "Market_and_Exchange_Names": "1-MONTH SOFR - CHICAGO MERCANTILE EXCHANGE",
      "Report_Date_as_MM_DD_YYYY": "2023-01-03",
      "Open_Interest_All": 123456,
      "Dealer_Positions_Long_All": 1000,
      "Dealer_Positions_Short_All": 500,
      "Asset_Mgr_Positions_Long_All": 2000,
      "Lev_Money_Positions_Long_All": 3000,
      ...
    },
    ...
  ]
}
```

### Key Fields (Financial Futures)

The fields included correspond to the standard "Traders in Financial Futures" report format:

*   **`Market_and_Exchange_Names`**: The specific instrument and exchange.
*   **`Report_Date_as_MM_DD_YYYY`**: The date of the report (normalized in JSON).
*   **`Open_Interest_All`**: Total open interest for the contract.
*   **Dealer / Intermediary**: positions held by sell-side dealers.
    *   `Dealer_Positions_Long_All`, `Short_All`, `Spread_All`
*   **Asset Manager / Institutional**: positions held by pension funds, endowments, etc.
    *   `Asset_Mgr_Positions_Long_All`, `Short_All`, `Spread_All`
*   **Leveraged Funds**: positions held by hedge funds and commodity trading advisors (CTAs).
    *   `Lev_Money_Positions_Long_All`, `Short_All`, `Spread_All`
*   **Other Reportables**:
    *   `Other_Rept_Positions_Long_All`, `Short_All`, `Spread_All`
*   **Non-Reportable**: Small traders not meeting reporting limits.
    *   `NonRept_Positions_Long_All`, `Short_All`

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Data Source

Data is sourced from the [U.S. Commodity Futures Trading Commission (CFTC)](https://www.cftc.gov/).

