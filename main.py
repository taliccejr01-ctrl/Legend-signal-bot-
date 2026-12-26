import os, time, json, urllib.request, threading
from http.server import HTTPServer, BaseHTTPRequestHandler

TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = "8225423085"

def send(text):
    data = json.dumps({"chat_id": CHAT_ID, "text": text}).encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data=data, headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req)

def get_closes():
    url = "https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=15m&limit=100"
    data = json.loads(urllib.request.urlopen(url).read())
    return [float(x[4]) for x in data]

def ema(prices, period):
    k = 2 / (period + 1)
    value = prices[0]
    for p in prices[1:]:
        value = p * k + value * (1 - k)
    return value

def rsi(prices, period=14):
    gains, losses = [], []
    for i in range(1, len(prices)):
        change = prices[i] - prices[i-1]
        gains.append(max(change, 0))
        losses.append(max(-change, 0))
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    if avg_loss == 0:
        return 100
    return 100 - (100 / (1 + avg_gain / avg_loss))

def check():
    prices = get_closes()
    price = prices[-1]
    fast = ema(prices, 9)
    slow = ema(prices, 21)
    r = rsi(prices)
    if fast > slow and r < 70:
        signal = "🟢 BUY / LONG"
    elif fast < slow and r > 30:
        signal = "🔴 SELL / SHORT"
    else:
        signal = "⚪ WAIT, no clear signal"
    send(f"Legend Signal Bot\n\nBTC/USDT 15m\nPrice: ${price:,.2f}\nRSI: {r:.1f}\nEMA9: {fast:,.2f}\nEMA21: {slow:,.2f}\n\nSignal: {signal}\n\nNot financial advice.")

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Legend Signal Bot is running")
    def log_message(self, *args):
        pass

def web():
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), Handler).serve_forever()

threading.Thread(target=web, daemon=True).start()
send("✅ Legend Signal Bot started. First BTC signal coming now.")

while True:
    try:
        check()
    except Exception as e:
        print(e)
    time.sleep(900)
