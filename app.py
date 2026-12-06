import streamlit as st
import pandas as pd
import requests
import time
import base64
import streamlit.components.v1 as components
from datetime import datetime, timezone, timedelta
from urllib.parse import quote
import gzip, json

IST = timezone(timedelta(hours=5, minutes=30))
def now_ist():
    return datetime.now(IST)

st.set_page_config(page_title="TOPU SCANNER V2 - FRESH", layout="wide")
st.title("TOPU SCANNER V2 - FRESH")
st.caption("Naya Clean Code | IST: " + now_ist().strftime("%d %b %Y, %I:%M:%S %p IST"))

# --- SIDEBAR ---
UPSTOX_TOKEN = st.sidebar.text_input("1. Upstox Token Dalo", type="password")
try:
    TELEGRAM_TOKEN = st.secrets.get("TELEGRAM_BOT_TOKEN", "")
    TELEGRAM_CHAT_ID = st.secrets.get("TELEGRAM_CHAT_ID", "")
except:
    TELEGRAM_TOKEN = ""
    TELEGRAM_CHAT_ID = ""
if not TELEGRAM_TOKEN:
    TELEGRAM_TOKEN = st.sidebar.text_input("2. Telegram Bot Token", type="password")
    TELEGRAM_CHAT_ID = st.sidebar.text_input("3. Telegram Chat ID")

ENABLE_TELEGRAM = st.sidebar.checkbox("Telegram Alert ON", value=True)
AUTO_REFRESH = st.sidebar.checkbox("Live Tick-Tick ON", value=True)
REFRESH_SEC = st.sidebar.slider("Tick Speed (Sec)", 3, 15, 5)
INTERVAL = st.sidebar.selectbox("EMA Candle Interval", ["1minute", "5minute", "15minute"], index=1)
MIN_RANGE_PCT = st.sidebar.slider("Min Range %", 0.5, 5.0, 1.5, 0.1)
MIN_VOLUME = st.sidebar.number_input("Min Volume", value=100000, step=10000)
st.sidebar.success("IST: " + now_ist().strftime("%I:%M:%S %p") + " | Repo: 6.0%")

if not UPSTOX_TOKEN:
    st.warning("Pehle Left Side me Upstox Token dalo!")
    st.stop()

# --- 139 STOCKS ---
PRO_LIST = ["RELIANCE","TCS","HDFCBANK","INFY","ICICIBANK","SBIN","BHARTIARTL","ITC","LT","HINDUNILVR","AXISBANK","KOTAKBANK","BAJFINANCE","ASIANPAINT","MARUTI","TITAN","SUNPHARMA","TATAMOTORS","TATASTEEL","JSWSTEEL","HINDALCO","COALINDIA","NTPC","POWERGRID","ONGC","BPCL","IOC","ADANIENT","ADANIPORTS","ULTRACEMCO","GRASIM","HDFCLIFE","SBILIFE","BAJAJFINSV","BAJAJ-AUTO","EICHERMOT","HEROMOTOCO","M&M","TVSMOTOR","ASHOKLEY","DRREDDY","CIPLA","DIVISLAB","APOLLOHOSP","LUPIN","ZYDUSLIFE","TORNTPHARM","AUROPHARMA","ALKEM","IPCALAB","WIPRO","HCLTECH","TECHM","LTIM","PERSISTENT","COFORGE","MPHASIS","TATACONSUM","NESTLEIND","BRITANNIA","DABUR","GODREJCP","MARICO","COLPAL","UBL","PIDILITIND","BERGEPAINT","HAVELLS","VOLTAS","DIXON","AMBUJACEM","SHREECEM","ACC","DLF","GODREJPROP","OBEROIRLTY","PRESTIGE","PHOENIXLTD","INDUSINDBK","FEDERALBNK","PNB","BANKBARODA","CANBK","UNIONBANK","IDFCFIRSTB","AUBANK","SHRIRAMFIN","CHOLAFIN","MUTHOOTFIN","PFC","RECLTD","IRFC","HAL","BEL","BDL","MAZAGON","COCHINSHIP","RVNL","IRCON","NBCC","NHPC","SJVN","TATAPOWER","ADANIGREEN","ADANIENSOL","TORNTPOWER","JSWENERGY","GAIL","PETRONET","IGL","JINDALSTEL","SAIL","NMDC","VEDL","HINDCOPPER","NATIONALUM","TATAELXSI","KPITTECH","TATACOMM","JIOFIN","ZOMATO","PAYTM","NYKAA","DMART","TRENT","VBL","JUBLFOOD","DEVYANI","TITAGARH","CGPOWER","SUZLON","INOXWIND","TATATECH","IDEA","CONCOR","IRCTC","BEML","KPIL","KALYANKJIL"]

SECTOR_MAP = {"HDFCBANK":"BANK","ICICIBANK":"BANK","AXISBANK":"BANK","KOTAKBANK":"BANK","SBIN":"BANK","PNB":"BANK","BANKBARODA":"BANK","CANBK":"BANK","UNIONBANK":"BANK","INDUSINDBK":"BANK","FEDERALBNK":"BANK","IDFCFIRSTB":"BANK","AUBANK":"BANK","BAJFINANCE":"FINANCE","BAJAJFINSV":"FINANCE","CHOLAFIN":"FINANCE","SHRIRAMFIN":"FINANCE","MUTHOOTFIN":"FINANCE","PFC":"FINANCE","RECLTD":"FINANCE","JIOFIN":"FINANCE","MARUTI":"AUTO","TATAMOTORS":"AUTO","M&M":"AUTO","BAJAJ-AUTO":"AUTO","EICHERMOT":"AUTO","HEROMOTOCO":"AUTO","TVSMOTOR":"AUTO","ASHOKLEY":"AUTO","TCS":"IT","INFY":"IT","HCLTECH":"IT","WIPRO":"IT","TECHM":"IT","LTIM":"IT","PERSISTENT":"IT","COFORGE":"IT","MPHASIS":"IT","TATAELXSI":"IT","KPITTECH":"IT","SUNPHARMA":"PHARMA","CIPLA":"PHARMA","DRREDDY":"PHARMA","DIVISLAB":"PHARMA","LUPIN":"PHARMA","AUROPHARMA":"PHARMA","ZYDUSLIFE":"PHARMA","ALKEM":"PHARMA","TORNTPHARM":"PHARMA","IPCALAB":"PHARMA","RELIANCE":"ENERGY","NTPC":"ENERGY","ONGC":"ENERGY","POWERGRID":"ENERGY","BPCL":"ENERGY","IOC":"ENERGY","GAIL":"ENERGY","TATAPOWER":"ENERGY","ADANIGREEN":"ENERGY","JSWENERGY":"ENERGY","TATASTEEL":"METAL","JSWSTEEL":"METAL","HINDALCO":"METAL","VEDL":"METAL","SAIL":"METAL","JINDALSTEL":"METAL","NMDC":"METAL","HAL":"DEFENCE","BEL":"DEFENCE","BDL":"DEFENCE","MAZAGON":"DEFENCE","COCHINSHIP":"DEFENCE","TITAN":"FMCG","HINDUNILVR":"FMCG","ITC":"FMCG","NESTLEIND":"FMCG","BRITANNIA":"FMCG","DABUR":"FMCG","TATACONSUM":"FMCG","DMART":"FMCG","TRENT":"FMCG","VBL":"FMCG","DLF":"REALTY","GODREJPROP":"REALTY","OBEROIRLTY":"REALTY","PRESTIGE":"REALTY","HDFCLIFE":"INSURANCE","SBILIFE":"INSURANCE"}
REPO_STOCKS = ["HDFCBANK","ICICIBANK","AXISBANK","KOTAKBANK","SBIN","PNB","BANKBARODA","CANBK","BAJFINANCE","BAJAJFINSV","CHOLAFIN","SHRIRAMFIN","PFC","RECLTD","DLF","GODREJPROP","OBEROIRLTY","MARUTI","TATAMOTORS","M&M","HEROMOTOCO"]
BANK_METER_STOCKS = ["HDFCBANK","ICICIBANK","AXISBANK","KOTAKBANK","SBIN"]

def send_telegram(msg):
    if not ENABLE_TELEGRAM or not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        return
    try:
        url = "https://api.telegram.org/bot" + TELEGRAM_TOKEN + "/sendMessage"
        requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": msg}, timeout=10)
    except:
        pass

# --- FRESH INSTRUMENT LOADER - NO CACHE, NO PURANA CHAKKAR ---
def get_all_instruments():
    urls = [
        "https://assets.upstox.com/market-quote/instruments/exchange/complete.json.gz",
        "https://assets.upstox.com/market-quote/instruments/exchange/NSE.json.gz",
    ]
    for url in urls:
        try:
            r = requests.get(url, timeout=30)
            if r.status_code != 200:
                continue
            data = gzip.decompress(r.content).decode()
            j = json.loads(data)
            m = {}
            for x in j:
                sym = x.get("tradingsymbol")
                key = x.get("instrument_key")
                if sym and key and "NSE_EQ" in str(key):
                    m[sym] = key
            if len(m) > 1000:
                return m, ""
        except Exception as e:
            continue
    return {}, "Instrument file khali hai"

ALL_MAP, MAP_ERR = get_all_instruments()
if MAP_ERR:
    st.error("❌ " + MAP_ERR)
    st.stop()
else:
    st.success(f"✅ Instrument List aa gayi - Total {len(ALL_MAP)} stocks | Teri List se mile {sum(1 for s in PRO_LIST if s in ALL_MAP)}")

_ema_cache = {}
def get_ema_data(token, key):
    now_ts = time.time()
    if key in _ema_cache:
        ct, cd = _ema_cache[key]
        if now_ts - ct < 60:
            return cd
    enc = quote(key, safe="")
    url = "https://api.upstox.com/v2/historical-candle/intraday/" + enc + "/" + INTERVAL
    headers = {"Accept": "application/json", "Authorization": "Bearer " + token}
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code != 200:
            return None
        candles = resp.json().get("data", {}).get("candles", [])
        if len(candles) < 10:
            return None
        candles = sorted(candles, key=lambda x: x[0])
        df = pd.DataFrame(candles, columns=["time", "open", "high", "low", "close", "volume", "oi"])
        df["ema9"] = df["close"].ewm(span=9, adjust=False, min_periods=1).mean()
        df["ema21"] = df["close"].ewm(span=21, adjust=False, min_periods=1).mean()
        df["ema26"] = df["close"].ewm(span=26, adjust=False, min_periods=1).mean()
        last = df.iloc[-1]
        avg_vol = df["volume"].mean() if len(df) > 0 else 0
        result = {"EMA9": round(float(last["ema9"]), 2), "EMA21": round(float(last["ema21"]), 2), "EMA26": round(float(last["ema26"]), 2), "AvgCandleVol": round(float(avg_vol), 0), "LastCandleVol": int(last["volume"])}
        _ema_cache[key] = (now_ts, result)
        return result
    except:
        return None

def get_full_scan(token, stock_names):
    url = "https://api.upstox.com/v2/market-quote/quotes"
    headers = {"Accept": "application/json", "Authorization": "Bearer " + token}
    results = []
    keys_list = [ALL_MAP[s] for s in stock_names if s in ALL_MAP]
    rev = {v: k for k, v in ALL_MAP.items()}
    progress = st.progress(0)
    total = len(keys_list)
    done = 0
    for i in range(0, len(keys_list), 100):
        batch = ",".join(keys_list[i:i+100])
        data = None
        for attempt in range(3):
            try:
                resp = requests.get(url, headers=headers, params={"instrument_key": batch}, timeout=15)
                if resp.status_code == 401:
                    st.error("❌ Token expire! Naya token dalo.")
                    return pd.DataFrame()
                if resp.status_code == 429:
                    time.sleep(5)
                    continue
                if resp.status_code != 200:
                    break
                data = resp.json().get("data", {})
                break
            except:
                time.sleep(2)
        if not data:
            continue
        for key, info in data.items():
            done += 1
            progress.progress(done / total if total > 0 else 1)
            stock = rev.get(key, key)
            ohlc = info.get("ohlc", {})
            ltp = info.get("last_price", 0) or 0
            prev = ohlc.get("close", 0) or 0
            high = ohlc.get("high", 0) or 0
            low = ohlc.get("low", 0) or 0
            vwap = info.get("average_price", 0) or 0
            vol = info.get("volume", 0) or 0
            buy_q = info.get("total_buy_quantity", 0) or 0
            sell_q = info.get("total_sell_quantity", 0) or 0
            if prev <= 0 or low <= 0 or high <= 0 or vol < MIN_VOLUME:
                continue
            chg = ((ltp - prev) / prev) * 100
            rng = ((high - low) / low) * 100
            if rng < MIN_RANGE_PCT:
                continue
            vwap_diff = ((ltp - vwap) / vwap) * 100 if vwap > 0 else 0
            bs = round(buy_q / sell_q, 2) if sell_q > 0 else 99.99
            tot = buy_q + sell_q
            buy_pct = round((buy_q / tot) * 100, 1) if tot > 0 else 0
            sell_pct = round((sell_q / tot) * 100, 1) if tot > 0 else 0
            results.append({"Stock": stock, "_key": key, "LTP": round(ltp, 2), "Chg_%": round(chg, 2), "Range_%": round(rng, 2), "Volume": int(vol), "Buy_Qty": int(buy_q), "Sell_Qty": int(sell_q), "Buy_%": buy_pct, "Sell_%": sell_pct, "Buy/Sell": bs, "VWAP": round(vwap, 2), "VWAP_Diff_%": round(vwap_diff, 2), "Above_VWAP": "✅" if ltp > vwap else "❌", "High_Se_Dur_%": round(((high - ltp) / high) * 100, 2), "Low_Se_Upar_%": round(((ltp - low) / low) * 100, 2)})
    if not results:
        return pd.DataFrame()
    df_temp = pd.DataFrame(results).sort_values(by="Chg_%", ascending=False).head(20)
    top_keys = set(df_temp["_key"].tolist())
    final = []
    for r in results:
        ema9 = ema21 = ema26 = 0
        ema_status = "OFF"
        vol_spike = 0
        avg_cv = 0
        last_cv = 0
        if r["_key"] in top_keys:
            ed = get_ema_data(token, r["_key"])
            if ed:
                ema9, ema21, ema26 = ed["EMA9"], ed["EMA21"], ed["EMA26"]
                avg_cv = ed["AvgCandleVol"]
                last_cv = ed["LastCandleVol"]
                if ema9 > ema21 > ema26:
                    ema_status = "BULLISH"
                elif ema9 < ema21 < ema26:
                    ema_status = "BEARISH"
                else:
                    ema_status = "MIXED"
                if ed["AvgCandleVol"] > 0:
                    vol_spike = round(ed["LastCandleVol"] / ed["AvgCandleVol"], 2)
        above_vwap = r["LTP"] > r["VWAP"]
        if ema_status == "BULLISH" and above_vwap and r["Chg_%"] > 0:
            signal = "🟢 STRONG BUY"
        elif ema_status == "BEARISH" and not above_vwap and r["Chg_%"] < 0:
            signal = "🔴 STRONG SELL"
        elif r["Chg_%"] > 0:
            signal = "🟢 UP"
        else:
            signal = "🔴 DOWN"
        repo_tag = ""
        if r["Stock"] in REPO_STOCKS:
            if r["Stock"] in ["HDFCBANK", "ICICIBANK", "AXISBANK", "KOTAKBANK", "SBIN", "PNB", "BANKBARODA", "CANBK"]:
                repo_tag = "BANK FAYDA" if r["Chg_%"] > 0 else "BANK DOWN?"
            elif r["Stock"] in ["BAJFINANCE", "BAJAJFINSV", "CHOLAFIN", "SHRIRAMFIN", "PFC", "RECLTD"]:
                repo_tag = "NBFC FAYDA"
            elif r["Stock"] in ["DLF", "GODREJPROP", "OBEROIRLTY"]:
                repo_tag = "REALTY FAYDA"
            elif r["Stock"] in ["MARUTI", "TATAMOTORS", "M&M", "HEROMOTOCO"]:
                repo_tag = "AUTO FAYDA"
        r.update({"Sector": SECTOR_MAP.get(r["Stock"], "OTHER"), "Avg_Candle_Vol": int(avg_cv), "Last_Candle_Vol": int(last_cv), "Vol_Spike": vol_spike, "EMA9": ema9, "EMA21": ema21, "EMA26": ema26, "EMA_Signal": ema_status, "Signal": signal, "Repo_Tag": repo_tag})
        r.pop("_key", None)
        final.append(r)
    df = pd.DataFrame(final)
    if not df.empty:
        df = df.sort_values(by="Chg_%", ascending=False)
    return df

st.subheader("🔥 PRO TOP-5 - FULL SIGNAL ke saath")
df_full = get_full_scan(UPSTOX_TOKEN, PRO_LIST)

if not df_full.empty:
    st.dataframe(df_full.head(5), use_container_width=True, hide_index=True)
    top1 = df_full.iloc[0]
    if top1["Signal"] == "🟢 STRONG BUY":
        send_telegram(f"TOPU STRONG BUY: {top1['Stock']} {top1['Chg_%']}% | EMA {top1['EMA_Signal']} | VWAP {top1['Above_VWAP']} | Vol Spike {top1['Vol_Spike']}x")
    st.markdown("---")
    st.subheader("📂 SECTOR WISE")
    sector_choice = st.selectbox("Sector Chuno", ["ALL (Sabhi)", "REPO IMPACT (Naya)", "BANK", "FINANCE", "AUTO", "IT", "PHARMA", "ENERGY", "METAL", "DEFENCE", "FMCG", "REALTY", "INSURANCE", "OTHER"])
    if sector_choice == "ALL (Sabhi)":
        df_show = df_full
    elif sector_choice == "REPO IMPACT (Naya)":
        df_show = df_full[df_full["Stock"].isin(REPO_STOCKS)]
    else:
        df_show = df_full[df_full["Sector"] == sector_choice]
    df_show = df_show.sort_values(by="Chg_%", ascending=False)
    if sector_choice == "BANK":
        st.markdown("### 🏦 BANK METER")
        bank_df = df_full[df_full["Stock"].isin(BANK_METER_STOCKS)].sort_values(by="Chg_%", ascending=False)
        if not bank_df.empty:
            avg = bank_df["Chg_%"].mean()
            c1, c2, c3 = st.columns(3)
            c1.metric("Bank Avg Chg %", f"{avg:.2f}%")
            c2.metric("Sabse Tez Bank", f"{bank_df.iloc[0]['Stock']} {bank_df.iloc[0]['Chg_%']}%")
            c3.metric("Sabse Slow Bank", f"{bank_df.iloc[-1]['Stock']} {bank_df.iloc[-1]['Chg_%']}%")
            st.dataframe(bank_df, use_container_width=True, hide_index=True)
        st.markdown("---")
    st.write(f"Total: {len(df_show)} stocks")
    st.dataframe(df_show, use_container_width=True, hide_index=True)
else:
    st.warning("Data nahi aaya - Token check kar ya Market band hai!")

if AUTO_REFRESH:
    time.sleep(REFRESH_SEC)
    st.rerun()
