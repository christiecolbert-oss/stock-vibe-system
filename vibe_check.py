import yfinance as yf

# The "Text Finder" Logic
ticker_symbol = "NVDA"

try:
    print(f"--- Accessing Yahoo Finance for {ticker_symbol}... ---")
    ticker = yf.Ticker(ticker_symbol)
    
    # Grabbing the latest price
    price = ticker.fast_info['last_price']
    
    print("------------------------------------------")
    print(f"SUCCESS: {ticker_symbol} is trading at ${price:.2f}")
    print("------------------------------------------")
    print("Your 'Text Finder' utility is officially ALIVE.")

except Exception as e:
    print(f"Vibe check failed. Error: {e}")

