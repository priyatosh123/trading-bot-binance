import streamlit as st
import pandas as pd
from datetime import datetime
import sys, os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bot.orders import place_order, format_response
from bot.client import BinanceFuturesClient
from bot.logging_config import setup_logger

logger = setup_logger()

# ── Page Config ──────────────────────────────────────────────
st.set_page_config(
    page_title="Binance Futures Bot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #0e1117; }
    .stButton>button {
        background-color: #f0b90b;
        color: #000;
        font-weight: bold;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        border: none;
    }
    .stButton>button:hover { background-color: #d4a309; }
    .metric-card {
        background: #1a1d27;
        border-radius: 10px;
        padding: 1rem;
        border-left: 4px solid #f0b90b;
        margin-bottom: 0.5rem;
    }
    .success-box {
        background: #0d2b1d;
        border: 1px solid #00c853;
        border-radius: 8px;
        padding: 1rem;
        color: #00e676;
    }
    .error-box {
        background: #2b0d0d;
        border: 1px solid #ff1744;
        border-radius: 8px;
        padding: 1rem;
        color: #ff5252;
    }
</style>
""", unsafe_allow_html=True)


# ── Session state for order history ──────────────────────────
if "order_history" not in st.session_state:
    st.session_state.order_history = []


# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/1/12/Binance_logo.svg", width=150)
    st.markdown("## ⚙️ Configuration")
    st.info("🟡 **Testnet Mode**\nAll orders go to Binance Futures Testnet. No real funds.")
    st.markdown("---")
    st.markdown("### 🔑 API Status")

    try:
        bfc = BinanceFuturesClient()
        if bfc.ping():
            st.success("✅ Connected to Testnet")
        else:
            st.error("❌ Cannot reach Testnet API")
    except EnvironmentError as e:
        st.error(f"❌ {e}")
        st.stop()

    st.markdown("---")
    st.markdown("### 📁 Quick Links")
    st.markdown("- [Testnet Dashboard](https://testnet.binancefuture.com)")
    st.markdown("- [API Docs](https://developers.binance.com/docs/derivatives/usds-margined-futures)")


# ── Main Header ───────────────────────────────────────────────
st.markdown("# 🤖 Binance Futures Testnet Trading Bot")
st.markdown("Place **Market**, **Limit**, and **Stop-Limit** orders on USDT-M Futures Testnet.")
st.divider()

# ── Account Balance ───────────────────────────────────────────
col_a1, col_a2, col_a3 = st.columns(3)
try:
    account = bfc.get_account_info()
    usdt_balance = next(
        (a["balance"] for a in account.get("assets", []) if a["asset"] == "USDT"),
        "N/A"
    )
    unrealized_pnl = account.get("totalUnrealizedProfit", "N/A")
    margin_balance = account.get("totalMarginBalance", "N/A")

    col_a1.metric("💰 USDT Balance", f"${float(usdt_balance):,.2f}" if usdt_balance != "N/A" else "N/A")
    col_a2.metric("📈 Unrealized PnL", f"${float(unrealized_pnl):,.2f}" if unrealized_pnl != "N/A" else "N/A")
    col_a3.metric("🏦 Margin Balance", f"${float(margin_balance):,.2f}" if margin_balance != "N/A" else "N/A")
except Exception as e:
    st.warning(f"⚠️ Could not fetch account info: {e}")

st.divider()

# ── Order Placement Form ──────────────────────────────────────
st.markdown("## 📋 Place New Order")

with st.form("order_form", clear_on_submit=False):
    col1, col2 = st.columns(2)

    with col1:
        symbol = st.selectbox(
            "Trading Pair",
            ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "DOGEUSDT"],
            help="Select the futures trading pair"
        )
        side = st.radio("Side", ["BUY", "SELL"], horizontal=True)
        order_type = st.selectbox(
            "Order Type",
            ["MARKET", "LIMIT", "STOP_MARKET", "STOP_LIMIT"],
            help="STOP_LIMIT triggers a limit order when stop price is hit ⭐"
        )

    with col2:
        quantity = st.number_input(
            "Quantity", min_value=0.001, value=0.001,
            step=0.001, format="%.3f",
            help="Number of contracts to trade"
        )
        price = st.number_input(
            "Limit Price (USD)",
            min_value=0.0, value=0.0,
            help="Required for LIMIT and STOP_LIMIT orders"
        )
        stop_price = st.number_input(
            "Stop Price (USD)",
            min_value=0.0, value=0.0,
            help="Required for STOP_MARKET and STOP_LIMIT orders"
        )

    # Dynamic info box based on order type selection
    type_info = {
        "MARKET":     "⚡ Executes immediately at best available price.",
        "LIMIT":      "📌 Executes only when price reaches your limit price.",
        "STOP_MARKET":"🛑 Triggers a market order when stop price is hit.",
        "STOP_LIMIT": "⭐ Triggers a limit order when stop price is hit. Best risk control.",
    }
    st.info(type_info.get(order_type, ""))

    submitted = st.form_submit_button("🚀 Place Order", use_container_width=True)


# ── Order Submission Logic ────────────────────────────────────
if submitted:
    clean_price = price if price > 0 else None
    clean_stop  = stop_price if stop_price > 0 else None

    with st.spinner("Placing order on testnet..."):
        try:
            response = place_order(
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=clean_price,
                stop_price=clean_stop,
            )

            formatted = format_response(response)
            st.markdown(f"""
            <div class="success-box">
                <strong>✅ Order Placed Successfully!</strong><br>
                Order ID: <code>{formatted['orderId']}</code> &nbsp;|&nbsp;
                Status: <code>{formatted['status']}</code> &nbsp;|&nbsp;
                Executed Qty: <code>{formatted['executedQty']}</code>
            </div>
            """, unsafe_allow_html=True)

            # Save to history
            st.session_state.order_history.append({
                "Time":       datetime.now().strftime("%H:%M:%S"),
                "Symbol":     formatted["symbol"],
                "Side":       formatted["side"],
                "Type":       formatted["type"],
                "Qty":        formatted["origQty"],
                "Price":      formatted["price"],
                "Stop Price": formatted["stopPrice"],
                "Avg Price":  formatted["avgPrice"],
                "Status":     formatted["status"],
                "Order ID":   formatted["orderId"],
            })

            logger.info(f"UI Order SUCCESS | {formatted}")

        except ValueError as e:
            st.markdown(f"""
            <div class="error-box">
                <strong>❌ Validation Error</strong><br>{str(e).replace(chr(10), '<br>')}
            </div>
            """, unsafe_allow_html=True)

        except Exception as e:
            st.markdown(f"""
            <div class="error-box">
                <strong>❌ Order Failed</strong><br>{e}
            </div>
            """, unsafe_allow_html=True)
            logger.error(f"UI Order FAILED: {e}")


# ── Order History Table ───────────────────────────────────────
st.divider()
st.markdown("## 📊 Order History (This Session)")

if st.session_state.order_history:
    df = pd.DataFrame(st.session_state.order_history)
    st.dataframe(
        df.style.applymap(
            lambda v: "color: #00e676" if v == "FILLED"
            else "color: #f0b90b" if v == "NEW"
            else "",
            subset=["Status"]
        ),
        use_container_width=True,
        hide_index=True,
    )
    if st.button("🗑️ Clear History"):
        st.session_state.order_history = []
        st.rerun()
else:
    st.info("No orders placed yet in this session.")


# ── Open Orders ───────────────────────────────────────────────
st.divider()
st.markdown("## 📂 Live Open Orders")

check_symbol = st.selectbox(
    "Check open orders for:",
    ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT"],
    key="open_order_symbol"
)

if st.button("🔄 Refresh Open Orders"):
    try:
        open_orders = bfc.get_open_orders(check_symbol)
        if open_orders:
            df_open = pd.DataFrame(open_orders)[
                ["orderId", "symbol", "side", "type", "origQty", "price", "stopPrice", "status", "time"]
            ]
            df_open["time"] = pd.to_datetime(df_open["time"], unit="ms")
            st.dataframe(df_open, use_container_width=True, hide_index=True)
        else:
            st.success(f"✅ No open orders for {check_symbol}")
    except Exception as e:
        st.error(f"Failed to fetch open orders: {e}")


# ── Footer ────────
st.divider()
st.caption("🔒 Testnet only — no real funds involved. Built for internship evaluation.")
