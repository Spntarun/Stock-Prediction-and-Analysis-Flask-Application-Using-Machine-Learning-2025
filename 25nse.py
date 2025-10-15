import os
import pandas as pd
import zipfile
import io
import requests
from datetime import datetime, timedelta

def download_bhavcopy(symbol, start_date, end_date, save_path="history.csv"):
    symbol = symbol.upper()
    headers = {'User-Agent': 'Mozilla/5.0'}
    date = start_date
    all_data = []

    while date <= end_date:
        # Skip weekends
        if date.weekday() >= 5:
            date += timedelta(days=1)
            continue

        day = date.strftime("%d")
        month = date.strftime("%b").upper()
        year = date.strftime("%Y")
        y_short = date.strftime("%y")
        date_str = f"{day}{month}{y_short}"

        url = f"https://www1.nseindia.com/content/historical/EQUITIES/{year}/{month}/cm{date_str}bhav.csv.zip"

        try:
            r = requests.get(url, headers=headers, timeout=10)

            # Check for valid zip content by looking at first few bytes (magic number)
            if r.status_code == 200 and r.content[:2] == b'PK':  # ZIP files start with 'PK'
                with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                    filename = z.namelist()[0]
                    with z.open(filename) as f:
                        df = pd.read_csv(f)
                        df = df[df['SYMBOL'] == symbol]
                        if not df.empty:
                            all_data.append(df)
                            print(f"✅ {symbol} on {date.strftime('%d-%m-%Y')} added.")
                        else:
                            print(f"➖ No data for {symbol} on {date.strftime('%d-%m-%Y')}")
            else:
                print(f"⚠️ Bhavcopy ZIP not found for {date.strftime('%d-%m-%Y')}")

        except Exception as e:
            print(f"❌ Error on {date.strftime('%d-%m-%Y')}: {e}")

        date += timedelta(days=1)

    # Save to CSV
    if all_data:
        final_df = pd.concat(all_data)
        final_df = final_df[['TIMESTAMP', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'TOTTRDQTY', 'SYMBOL']]
        final_df.columns = ['date', 'open', 'high', 'low', 'close', 'volume', 'Name']
        final_df.to_csv(save_path, index=False)
        print(f"\n✅ Data saved to: {save_path}")
    else:
        print("\n🚫 No data found in the given range.")

# ✅ Example Usage
download_bhavcopy(
    symbol="RELIANCE",
    start_date=datetime(2024, 12, 30),
    end_date=datetime(2025, 1, 10),
    save_path="RELIANCE_history.csv"
)
