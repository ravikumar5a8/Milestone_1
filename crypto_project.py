import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import requests
from collections import defaultdict


# Define coins

coins = [
    {'id': 'bitcoin', 'symbol': 'BTC'},
    {'id': 'ethereum', 'symbol': 'ETH'},
    {'id': 'solana', 'symbol': 'SOL'}
]

all_data = []


# Fetch 30-day data for each coin

for coin in coins:
    url = f"https://api.coingecko.com/api/v3/coins/{coin['id']}/market_chart?vs_currency=usd&days=30"
    response = requests.get(url)
    data = response.json()
    
    prices = data.get('prices', [])
    volumes = data.get('total_volumes', [])

    if not prices or not volumes:
        print(f"Warning: No market data for {coin['id']}. Skipping.")
        continue

    # Group by date
    daily_data = defaultdict(lambda: {'prices': [], 'volumes': []})
    for i in range(len(prices)):
        timestamp = prices[i][0] / 1000
        date_str = pd.to_datetime(timestamp, unit='s').strftime('%Y-%m-%d')
        daily_data[date_str]['prices'].append(prices[i][1])
        daily_data[date_str]['volumes'].append(volumes[i][1])
    
    # Fetch current price safely
    curr_url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin['id']}&vs_currencies=usd"
    curr_response = requests.get(curr_url).json()
    curr_price = curr_response.get(coin['id'], {}).get('usd', None)
    
    if curr_price is None:
        print(f"Warning: Current price for {coin['id']} not found. Using last available high as fallback.")
        curr_price = max([p[1] for p in prices])

    # Prepare final daily data
    for date, values in daily_data.items():
        high = max(values['prices'])
        low = min(values['prices'])
        total_volume = sum(values['volumes'])
        all_data.append([date, coin['id'], coin['symbol'], high, low, curr_price, total_volume])


# Create DataFrame

df = pd.DataFrame(all_data, columns=['Date', 'Coin', 'Symbol', 'High', 'Low', 'Current Price', 'Total Volume'])
df['Date'] = pd.to_datetime(df['Date'])  # ensure Date is datetime

# Save CSV
df.to_csv('crypto_portfolio_30days.csv', index=False)
print("CSV saved as 'crypto_portfolio_30days.csv'")

# EDA: Numerical Summary

print("\n---- Portfolio Numerical Summary ----\n")
for coin in coins:
    coin_df = df[df['Coin'] == coin['id']]
    if coin_df.empty:
        print(f"No data available for {coin['symbol']} ({coin['id']})\n")
        continue
    avg_high = coin_df['High'].mean()
    avg_low = coin_df['Low'].mean()
    avg_vol = coin_df['Total Volume'].mean()
    volatility = (coin_df['High'] - coin_df['Low']).mean()
    curr_price = coin_df['Current Price'].iloc[-1]
    
    print(f"{coin['symbol']} ({coin['id']}):")
    print(f"  Current Price: ${curr_price:.2f}")
    print(f"  Average High: ${avg_high:.2f}")
    print(f"  Average Low: ${avg_low:.2f}")
    print(f"  Average Total Volume: {avg_vol:,.0f}")
    print(f"  Average Volatility (High-Low): ${volatility:.2f}\n")
plt.figure(figsize=(12,6))
for coin in coins:
    coin_df = df[df['Coin'] == coin['id']]
    if coin_df.empty:
        continue
    plt.plot(coin_df['Date'], coin_df['High'], label=f"{coin['symbol']} High")
    plt.plot(coin_df['Date'], coin_df['Low'], label=f"{coin['symbol']} Low")
    plt.plot(coin_df['Date'], coin_df['Current Price'], linestyle='--', label=f"{coin['symbol']} Current")

# Format x-axis as dates
plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
plt.gca().xaxis.set_major_locator(mdates.DayLocator(interval=3))  # show every 3rd day
plt.xticks(rotation=45)
plt.xlabel('Date')
plt.ylabel('Price (USD)')
plt.title('High, Low, and Current Prices of 3 Coins (30 Days)')
plt.legend()
plt.tight_layout()
plt.show()
