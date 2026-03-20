text
# 🤖 Binance Futures Testnet Trading Bot

A Python-based trading bot that places **Market**, **Limit**, and **Stop-Limit** orders on
Binance Futures Testnet (USDT-M). Features both a **CLI interface** and a **Streamlit web UI**.

> ⚠️ **Testnet only** — No real funds are used. All orders go to `testnet.binancefuture.com`.

---

## 📁 Project Structure

trading_bot/
├── bot/
│ ├── init.py
│ ├── client.py # Binance API client wrapper (with auto time-sync)
│ ├── orders.py # Order placement logic
│ ├── validators.py # Input validation
│ └── logging_config.py # Rotating log file setup
├── ui/
│ └── app.py # Streamlit web UI (Bonus)
├── logs/
│ ├── trading.log # All API requests, responses, debug info
│ └── errors.log # Error-only log for quick debugging
├── cli.py # CLI entry point
├── .env # API credentials (never committed)
├── .gitignore
├── requirements.txt
└── README.md

text

---

## ⚙️ Setup Steps

### 1. Get Testnet API Keys

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Click **"Login with Binance"** and authorize
3. Scroll down → click the **"API Key"** tab
4. Copy your **API Key** and **Secret Key** (Secret shown only once!)

> No deposit, no KYC, no real money needed. You get $5,000 demo USDT automatically.

---

### 2. Clone / Download the Project

```bash
git clone https://github.com/YOUR_USERNAME/trading_bot.git
cd trading_bot
3. Create Virtual Environment
bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
4. Install Dependencies
bash
pip install -r requirements.txt
5. Configure API Keys
Create a .env file in the project root:

text
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
Never share or commit this file. It is already listed in .gitignore.

6. Verify Connection
bash
python -c "from bot.client import BinanceFuturesClient; c = BinanceFuturesClient(); print(c.ping())"
Expected output:

text
True
🚀 How to Run
Option A — Streamlit Web UI (Recommended)
bash
streamlit run ui/app.py
Open your browser at: http://localhost:8501

Features:

Live account balance display

Place Market, Limit, Stop-Limit orders via form

Session order history table

Live open orders viewer

Real-time API connection status

Option B — CLI (Command Line)
Market BUY
bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002
Limit SELL
bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.002 --price 90000
Stop-Limit SELL ⭐ (Bonus Order Type)
bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.002 --stop-price 82000 --price 81500
Stop-Market SELL
bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.002 --stop-price 82000
View Help
bash
python cli.py --help
📋 CLI Output Example
text
══════════════════════════════════════════════════════
  📋 ORDER REQUEST
══════════════════════════════════════════════════════
  symbol          : BTCUSDT
  side            : BUY
  order_type      : MARKET
  quantity        : 0.002
  price           : N/A
  stop_price      : N/A

══════════════════════════════════════════════════════
  ✅  ORDER RESPONSE
══════════════════════════════════════════════════════
  orderId         : 123456789
  symbol          : BTCUSDT
  status          : FILLED
  side            : BUY
  type            : MARKET
  origQty         : 0.002
  executedQty     : 0.002
  avgPrice        : 84321.50
  price           : 0
  stopPrice       : 0
══════════════════════════════════════════════════════

  🎯 Order FILLED immediately (market execution)

✅ Order placed successfully!
📝 Order Types Supported
Order Type	Description	Required Fields
MARKET	Executes immediately at best price	symbol, side, quantity
LIMIT	Executes when price reaches target	symbol, side, quantity, price
STOP_MARKET	Triggers market order at stop price	symbol, side, quantity, stop-price
STOP_LIMIT ⭐	Triggers limit order at stop price	symbol, side, quantity, price, stop-price
📊 Logging
Logs are automatically created in the logs/ folder:

File	Contents
logs/trading.log	All API requests, responses, order details (DEBUG level)
logs/errors.log	Errors only — quick debugging reference
Log format:

text
[2026-03-20 22:52:14] [INFO    ] [client] Binance Futures Testnet client initialized.
[2026-03-20 22:52:51] [INFO    ] [orders] Placing MARKET BUY | BTCUSDT | qty=0.002
[2026-03-20 22:52:52] [INFO    ] [client] Order response: {'orderId': 123456, 'status': 'FILLED' ...}
✅ Minimum Order Quantities (Testnet)
Symbol	Min Quantity	Reason
BTCUSDT	0.002	Notional must be ≥ $100
ETHUSDT	0.05	Notional must be ≥ $100
BNBUSDT	0.2	Notional must be ≥ $100
SOLUSDT	1	Notional must be ≥ $100
DOGEUSDT	200	Notional must be ≥ $100
🔧 Assumptions
All orders are placed on Binance USDT-M Futures Testnet only

The bot auto-corrects PC clock vs server time offset (fixes -1021 timestamp errors)

STOP_LIMIT chosen as the bonus order type — most practical for real risk management

Logs use rotating files (max 5MB each, 3 backups) to avoid disk bloat

CLI uses argparse from Python standard library — no extra dependencies

📦 Requirements
text
python-binance==1.0.19
python-dotenv==1.0.0
streamlit==1.32.0
pandas==2.2.1
requests==2.31.0
Install all with:

bash
pip install -r requirements.txt
🗂️ Tech Stack
Layer	Technology
Language	Python 3.10+
Exchange API	python-binance (testnet mode)
Web UI	Streamlit
CLI	argparse
Config	python-dotenv
Logging	Python logging + RotatingFileHandler
👤 Author
Priyatosh Tripathi
Internship Application Task — Python Developer (Trading Bot)

text

***

## After Pasting

Save with `Ctrl + S`, then push to GitHub:

```powershell
git init
git add .
git commit -m "feat: Binance Futures Testnet Trading Bot with CLI and Streamlit UI"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/trading_bot.git
git push -u origin main