import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
#from forex_python.converter import CurrencyRates
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import requests

# -----------------------------
# CONFIG
# -----------------------------
GRAMS_PER_OUNCE = 31.1035
PURITY_22K = 0.916
PAWN_GRAMS = 8

# -----------------------------
# STEP 1: Get Gold Price (USD)
# -----------------------------
def get_gold_data():
    end_date = datetime.today()
    start_date = end_date - timedelta(days=180)  # 6 months

    gold = yf.download("GC=F", start=start_date, end=end_date)
    gold = gold[['Close']]
    gold.rename(columns={'Close': 'Gold_USD_per_oz'}, inplace=True)

    return gold

def get_usd_lkr_google():
    try:
        url = "https://www.google.com/finance/quote/USD-LKR"
        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        response = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(response.text, "html.parser")

        # Google Finance price class (may change in future)
        price_tag = soup.find("div", class_="YMlKec fxKbKc")

        if price_tag:
            rate = float(price_tag.text.replace(",", ""))
            print(f"✅ Google fallback USD/LKR: {rate}")
            return rate

    except Exception as e:
        print("⚠️ Google scrape failed")

    return None

# -----------------------------
# STEP 2: Get USD/LKR
# -----------------------------
#def get_usd_lkr():
#    c = CurrencyRates()
#    rate = c.get_rate('USD', 'LKR')
#    return rate

def get_usd_lkr():
    sources = [
        "https://api.exchangerate.host/latest?base=USD&symbols=LKR",
        "https://open.er-api.com/v6/latest/USD"
    ]

    for url in sources:
        try:
            response = requests.get(url, timeout=5)
            data = response.json()

            if "rates" in data and "LKR" in data["rates"]:
                rate = data["rates"]["LKR"]
                print(f"✅ USD/LKR fetched: {rate:.2f}")
                return rate

        except:
            print(f"⚠️ Source failed: {url}")

    # -----------------------------
    # GOOGLE FALLBACK
    # -----------------------------
    print("❌ All sources failed. Scraping from google finance")

    rate = get_usd_lkr_google()
    if rate:
        return rate

    # Last fallback (last safety)
    print("❌ Google also failed. Using fallback value 310")
    return 310

# -----------------------------
# STEP 3: Convert to LKR 22K pawn
# -----------------------------
def convert_to_lkr(gold_df, usd_lkr):
    gold_df['Price_LKR_per_oz'] = gold_df['Gold_USD_per_oz'] * usd_lkr

    # Convert to gram (22K)
    gold_df['Price_LKR_per_gram_22K'] = (
        gold_df['Price_LKR_per_oz'] / GRAMS_PER_OUNCE
    ) * PURITY_22K

    # Convert to pawn (8g)
    gold_df['Price_LKR_per_pawn'] = gold_df['Price_LKR_per_gram_22K'] * PAWN_GRAMS

    return gold_df

# -----------------------------
# STEP 4: Plot
# -----------------------------
def plot_gold(df):
    plt.figure(figsize=(12, 6))

    plt.plot(df.index, df['Price_LKR_per_pawn'], linewidth=2)

    plt.title("Sri Lanka 22K Gold Price (Pawn - 8g)\nLast 6 Months (Live Model)")
    plt.xlabel("Date")
    plt.ylabel("Price (LKR)")
    plt.grid(True)

    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

# -----------------------------
# MAIN
# -----------------------------
def main():
    print("Fetching gold data...")
    gold_df = get_gold_data()

    print("Fetching USD/LKR...")
    usd_lkr = get_usd_lkr()
    print(f"USD/LKR Rate: {usd_lkr:.2f}")

    print("Converting prices...")
    gold_df = convert_to_lkr(gold_df, usd_lkr)

    print("Latest Price (Pawn): Rs.",
          int(gold_df['Price_LKR_per_pawn'].iloc[-1]))

    plot_gold(gold_df)

if __name__ == "__main__":
    main()