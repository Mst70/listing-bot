import requests
import time
import os

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
INTERVAL = 15  # هر چند دقیقه یکبار بررسی

previous_listings = set()

def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message, "parse_mode": "HTML"}
    try:
        requests.post(url, data=payload, timeout=10)
    except Exception as e:
        print(f"خطا در ارسال پیام: {e}")

def get_listings(exchange, url, parse_func):
    try:
        r = requests.get(url, timeout=10).json()
        return parse_func(r, exchange)
    except:
        return []

def parse_binance(data, exchange):
    return [{"name": item.get("symbol", ""), "exchange": exchange, "importance": "⭐⭐⭐⭐⭐",
             "link": f"https://www.binance.com/en/trade/{item.get('symbol', '')}_USDT"}
            for item in data.get("data", [])]

def parse_kucoin(data, exchange):
    return [{"name": item.get("symbol", ""), "exchange": exchange, "importance": "⭐⭐⭐⭐",
             "link": f"https://www.kucoin.com/trade/{item.get('symbol', '')}"}
            for item in data.get("data", {}).get("items", [])]

def parse_okx(data, exchange):
    return [{"name": item.get("instId", ""), "exchange": exchange, "importance": "⭐⭐⭐⭐",
             "link": f"https://www.okx.com/trade-spot/{item.get('instId', '').replace('-', '_')}"}
            for item in data.get("data", [])]

def parse_bybit(data, exchange):
    return [{"name": item.get("name", ""), "exchange": exchange, "importance": "⭐⭐⭐⭐",
             "link": f"https://www.bybit.com/en/trade/spot/{item.get('name', '')}"}
            for item in data.get("result", [])]

def parse_gate(data, exchange):
    return [{"name": item.get("id", ""), "exchange": exchange, "importance": "⭐⭐⭐",
             "link": f"https://www.gate.io/trade/{item.get('id', '').upper()}_USDT"}
            for item in data]

exchanges = [
    ("Binance", "https://www.binance.com/bapi/composite/v1/public/marketing/symbol/list", parse_binance),
    ("KuCoin", "https://api.kucoin.com/api/v1/market/allTickers", parse_kucoin),
    ("OKX", "https://www.okx.com/api/v5/public/instruments?instType=SPOT", parse_okx),
    ("Bybit", "https://api.bybit.com/spot/v3/public/symbols", parse_bybit),
    ("Gate.io", "https://api.gateio.ws/api/v4/spot/currency_pairs", parse_gate)
]

while True:
    all_new = []
    for name, url, parser in exchanges:
        listings = get_listings(name, url, parser)
        for l in listings:
            key = (l["exchange"], l["name"])
            if key not in previous_listings:
                previous_listings.add(key)
                all_new.append(l)

    if all_new:
        for item in all_new:
            msg = f"📢 لیستینگ جدید\nنام: {item['name']}\nصرافی: {item['exchange']}\nاهمیت: {item['importance']}\nلینک: {item['link']}"
            send_telegram_message(msg)

    time.sleep(INTERVAL * 60)
