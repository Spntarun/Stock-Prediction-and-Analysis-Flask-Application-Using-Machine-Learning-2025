import yfinance as yf
import pandas as pd

def get_stock_data():
    # Prompt the user for the NSE ticker symbol
    # (For NSE stocks, append ".NS" at the end. For example: "RELIANCE.NS")
    ticker_input = input("Enter the NSE ticker symbol (e.g. 'RELIANCE.NS'): ").strip().upper()
    
    # Create a Ticker object from yfinance
    stock = yf.Ticker(ticker_input)
    
    # Download historical data using the maximum period available ("max")
    print(f"Downloading historical data for {ticker_input}...")
    data = stock.history(period="max")
    
    if data.empty:
        print("No data was returned. Please check if the ticker symbol is correct and try again.")
        return
    
    # Display the downloaded data
    print("\nHistorical Data:")
    print(data)

    '''
    # Optionally, ask the user if they want to save the data to a CSV file
    save_option = input("\nDo you want to save the data to a CSV file? (y/n): ").strip().lower()
    if save_option == 'y':
    '''
    # Remove .NS for filename clarity if present
    file_name = './individual_stocks_5yr/'+str(ticker_input.replace(".NS", ""))+'_data.csv'
    data.to_csv(file_name)
    print(f"Data saved to {file_name}")

if __name__ == "__main__":
    get_stock_data()
