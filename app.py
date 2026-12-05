import streamlit as st
import pandas as pd
import requests
import time
from datetime import datetime, time as dtime, timezone, timedelta
from urllib.parse import quote

IST = timezone(timedelta(hours=5, minutes=30))
def now_ist():
    return datetime.now(IST)

st.set_page_config(page_title="TOPU SCANNER - PRO + REPO", layout="wide")
st.title("🔥 TOPU SCANNER - PRO + REPO IMPACT")
st.caption(f"Bank Nifty Meter + Repo Impact | IST: {now_ist().strftime('%d %b %Y, %I:%M:%S %p IST')}")

UPSTOX_TOKEN = st.sidebar.text_input("1. Upstox Token Dalo (Dashboard Pe)", type="password")
try:
    TELEGRAM_TOKEN = st.secrets.get("TELEGRAM_BOT_TOKEN", "")
    TELEGRAM_CHAT_ID = st.secrets.get("TELEGRAM_CHAT_ID", "")
except:
    TELEGRAM_TOKEN = ""; TELEGRAM_CHAT_ID = ""
if not TELEGRAM_TOKEN:
    TELEGRAM_TOKEN = st.sidebar.text_input("2. Telegram Bot Token", type="password")
    TELEGRAM_CHAT_ID = st.sidebar.text_input("3. Telegram Chat ID")

ENABLE_TELEGRAM = st.sidebar.checkbox("Telegram Alert ON", value=True)
AUTO_REFRESH = st.sidebar.checkbox("⚡ Live Tick-Tick ON (Har 5 Sec)", value=True)
REFRESH_SEC = st.sidebar.slider("Tick Speed (Sec)", 3, 15, 5, 1)
INTERVAL = st.sidebar.selectbox("EMA Candle Interval", ["1minute", "5minute", "15minute"], index=1)
MIN_RANGE_PCT = st.sidebar.slider("Min Range %", 0.5, 5.0, 1.5, 0.1)
MIN_VOLUME = st.sidebar.number_input("Min Volume", value=100000, step=10000)
st.sidebar.success(f"🕐 IST: {now_ist().strftime('%I:%M:%S %p')} | Repo Rate: 6.0% (RBI 4 Dec)")

if not UPSTOX_TOKEN:
    st.warning("👈 Pehle Left Side me Upstox Token dalo!")
    st.stop()

# ================= NAYA - REPO IMPACT SECTOR =================
# Ye wale Stock Repo Rate se sabse zyada hilte hai
REPO_SECTOR = {
    "HDFCBANK":"NSE_EQ|INE040A01034", "ICICIBANK":"NSE_EQ|INE090A01021", "AXISBANK":"NSE_EQ|INE238A01034",
    "KOTAKBANK":"NSE_EQ|INE237A01028", "SBIN":"NSE_EQ|INE062A01020", "PNB":"NSE_EQ|INE608A01012",
    "BANKBARODA":"NSE_EQ|INE028A01039", "CANBK":"NSE_EQ|INE476A01014",
    "BAJFINANCE":"NSE_EQ|INE296A01024", "BAJAJFINSV":"NSE_EQ|INE918I01026", "CHOLAFIN":"NSE_EQ|INE121A01024",
    "SHRIRAMFIN":"NSE_EQ|INE721A01013", "M&MFIN":"NSE_EQ|INE774D01024", "PFC":"NSE_EQ|INE134E01011", "RECLTD":"NSE_EQ|INE020B01018",
    "DLF":"NSE_EQ|INE271C01023", "GODREJPROP":"NSE_EQ|INE484J01027", "OBEROIRLTY":"NSE_EQ|INE093I01010",
    "MARUTI":"NSE_EQ|INE585B01010", "TATAMOTORS":"NSE_EQ|INE155A01022", "M&M":"NSE_EQ|INE101A01026", "HEROMOTOCO":"NSE_EQ|INE472A01039"
}
# Bank Nifty Meter ke liye - Sirf 5 Bade Bank
BANK_METER_STOCKS = {"HDFCBANK":"NSE_EQ|INE040A01034","ICICIBANK":"NSE_EQ|INE090A01021","AXISBANK":"NSE_EQ|INE238A01034","KOTAKBANK":"NSE_EQ|INE237A01028","SBIN":"NSE_EQ|INE062A01020"}

SECTORS = {
    "🔥 REPO IMPACT (Naya)": REPO_SECTOR,
    "PSU BANK": {"SBIN":"NSE_EQ|INE062A01020","PNB":"NSE_EQ|INE608A01012","BANKBARODA":"NSE_EQ|INE028A01039","CANBK":"NSE_EQ|INE476A01014","UNIONBANK":"NSE_EQ|INE692A01016","IOB":"NSE_EQ|INE565A01029","UCOBANK":"NSE_EQ|INE691A01018","MAHABANK":"NSE_EQ|INE457A01016","CENTRALBK":"NSE_EQ|INE483A01010","PSB":"NSE_EQ|INE608A01012"},
    "PRIVATE BANK": {"HDFCBANK":"NSE_EQ|INE040A01034","ICICIBANK":"NSE_EQ|INE090A01021","AXISBANK":"NSE_EQ|INE238A01034","KOTAKBANK":"NSE_EQ|INE237A01028","INDUSINDBK":"NSE_EQ|INE095A01012","FEDERALBNK":"NSE_EQ|INE171A01029","IDFCFIRSTB":"NSE_EQ|INE092T01019","BANDHANBNK":"NSE_EQ|INE545U01014","YESBANK":"NSE_EQ|INE528G01027","RBLBANK":"NSE_EQ|INE976G01028"},
    "FINANCE / NBFC": {"BAJFINANCE":"NSE_EQ|INE296A01024","BAJAJFINSV":"NSE_EQ|INE918I01026","CHOLAFIN":"NSE_EQ|INE121A01024","M&MFIN":"NSE_EQ|INE774D01024","SHRIRAMFIN":"NSE_EQ|INE721A01013","PFC":"NSE_EQ|INE134E01011","RECLTD":"NSE_EQ|INE020B01018","LICHSGFIN":"NSE_EQ|INE115A01026"},
    "AUTO": {"MARUTI":"NSE_EQ|INE585B01010","TATAMOTORS":"NSE_EQ|INE155A01022","M&M":"NSE_EQ|INE101A01026","BAJAJ-AUTO":"NSE_EQ|INE917I01010","HEROMOTOCO":"NSE_EQ|INE472A01039","EICHERMOT":"NSE_EQ|INE066A01013","TVSMOTOR":"NSE_EQ|INE494B01023","ASHOKLEY":"NSE_EQ|INE208A01029","BOSCHLTD":"NSE_EQ|INE323A01026","MRF":"NSE_EQ|INE883A01011"},
    "IT": {"TCS":"NSE_EQ|INE467B01029","INFY":"NSE_EQ|INE009A01021","HCLTECH":"NSE_EQ|INE860A01027","WIPRO":"NSE_EQ|INE075A01022","TECHM":"NSE_EQ|INE669C01036","LTIM":"NSE_EQ|INE214T01019","PERSISTENT":"NSE_EQ|INE262H01013","COFORGE":"NSE_EQ|INE591G01017","MPHASIS":"NSE_EQ|INE356A01018","LTTS":"NSE_EQ|INE010V01017"},
    "PHARMA": {"SUNPHARMA":"NSE_EQ|INE044A01036","CIPLA":"NSE_EQ|INE059A01026","DRREDDY":"NSE_EQ|INE089A01023","DIVISLAB":"NSE_EQ|INE361B01024","LUPIN":"NSE_EQ|INE326A01037","AUROPHARMA":"NSE_EQ|INE406A01037","ZYDUSLIFE":"NSE_EQ|INE482A01032","ALKEM":"NSE_EQ|INE540L01014","TORNTPHARM":"NSE_EQ|INE703B01027","BIOCON":"NSE_EQ|INE376G01013"},
    "ENERGY / OIL / POWER": {"RELIANCE":"NSE_EQ|INE002A01018","NTPC":"NSE_EQ|INE733E01010","ONGC":"NSE_EQ|INE213A01029","POWERGRID":"NSE_EQ|INE752E01010","ADANIPOWER":"NSE_EQ|INE814H01011","TATAPOWER":"NSE_EQ|INE245A01021","COALINDIA":"NSE_EQ|INE522F01014","BPCL":"NSE_EQ|INE029A01011","IOC":"NSE_EQ|INE242A01010","GAIL":"NSE_EQ|INE129A01019"},
    "METAL / DEFENCE": {"BEL":"NSE_EQ|INE167A01023","HAL":"NSE_EQ|INE066F01012","TATASTEEL":"NSE_EQ|INE081A01020","HINDALCO":"NSE_EQ|INE074A01025","JSWSTEEL":"NSE_EQ|INE019A01038","VEDL":"NSE_EQ|INE205A01025","SAIL":"NSE_EQ|INE114A01011","MAZAGON":"NSE_EQ|INE249Z01012","COCHINSHIP":"NSE_EQ|INE704P01025","BHEL":"NSE_EQ|INE257A01026"},
    "FMCG / RETAIL": {"TITAN":"NSE_EQ|INE280A01028","TRENT":"NSE_EQ|INE849A01020","HINDUNILVR":"NSE_EQ|INE030A01027","ITC":"NSE_EQ|INE154A01025","NESTLEIND":"NSE_EQ|INE239A01016","BRITANNIA":"NSE_EQ|INE216A01030","DABUR":"NSE_EQ|INE016A01026","TATACONSUM":"NSE_EQ|INE187A01029","DMART":"NSE_EQ|INE192R01011","VBL":"NSE_EQ|INE200M01039"},
    "REALTY / INFRA": {"DLF":"NSE_EQ|INE271C01023","GODREJPROP":"NSE_EQ|INE484J01027","OBEROIRLTY":"NSE_EQ|INE093I01010","PRESTIGE":"NSE_EQ|INE811K01011","LT":"NSE_EQ|INE018A01030","ADANIENT":"NSE_EQ|INE423A01024","ADANIPORTS":"NSE_EQ|INE742F01042","IRFC":"NSE_EQ|INE883L01015","RVNL":"NSE_EQ|INE415G01027","NBCC":"NSE_EQ|INE095N01024"},
    "INSURANCE": {"LICI":"NSE_EQ|INE0J1Y01017","HDFCLIFE":"NSE_EQ|INE795G01014","SBILIFE":"NSE_EQ|INE123W01016","ICICIPRULI":"NSE_EQ|INE726G01019","ICICIGI":"NSE_EQ|INE765G01017","STARHEALTH":"NSE_EQ|INE575P01011"},
}

def is_market_open():
    now = now_ist()
    if now.weekday() >= 5: return False
    return dtime(9,15) <= now.time() <= dtime(15,30)

def send_telegram(msg):
    if not ENABLE_TELEGRAM or not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID: return
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": msg, "disable_notification": False}, timeout=10)
    except: pass

_ema_cache = {}
def get_ema_data(access_token, instrument_key):
    now_ts = time.time()
    if instrument_key in _ema_cache:
        ct, cd = _ema_cache[instrument_key]
        if now_ts - ct < 60: return cd
    encoded_key = quote(instrument_key, safe="")
    url = f"https://api.upstox.com/v2/historical-candle/intraday/{encoded_key}/{INTERVAL}"
    headers = {"Accept": "application/json", "Authorization": f"Bearer {access_token}"}
    try:
        resp = requests.get(url, headers=headers, timeout=15)
        if resp.status_code != 200: return None
        candles = resp.json().get("data", {}).get("candles", [])
        if len(candles) < 10: return None
        candles = sorted(candles, key=lambda x: x[0])
        df = pd.DataFrame(candles, columns=["time","open","high","low","close","volume","oi"])
        df["ema9"] = df["close"].ewm(span=9, adjust=False, min_periods=1).mean()
        df["ema21"] = df["close"].ewm(span=21, adjust=False, min_periods=1).mean()
        df["ema26"] = df["close"].ewm(span=26, adjust=False, min_periods=1).mean()
        last = df.iloc[-1]
        avg_vol = df["volume"].mean() if len(df)>0 else 0
        result = {"EMA9": round(float(last["ema9"]),2), "EMA21": round(float(last["ema21"]),2), "EMA26": round(float(last["ema26"]),2), "AvgCandleVol": round(float(avg_vol),0), "LastCandleVol": int(last["volume"])}
        _ema_cache[instrument_key] = (now_ts, result)
        return result
    except: return None

def get_quotes_simple(access_token, stock_dict):
    url = "https://api.upstox.com/v2/market-quote/quotes"
    headers = {"Accept": "application/json", "Authorization": f"Bearer {access_token}"}
    keys_list = list(stock_dict.values())
    key_to_name = {v:k for k,v in stock_dict.items()}
    out = {}
    for i in range(0, len(keys_list), 500):
        batch_keys = ",".join(keys_list[i:i+500])
        try:
            response = requests.get(url, headers=headers, params={"instrument_key": batch_keys}, timeout=15)
            if response.status_code != 200: continue
            data = response.json().get("data", {})
            for key, info in data.items():
                stock_name = key_to_name.get(key, key)
                ohlc = info.get("ohlc", {}); ltp = info.get("last_price",0) or 0
                prev_close = ohlc.get("close",0) or 0
                if prev_close>0:
                    out[stock_name] = {"LTP": round(ltp,2), "Chg_%": round(((ltp-prev_close)/prev_close)*100,2)}
        except: pass
    return out

def get_pro_market_scan(access_token, stock_dict, is_repo=False):
    url = "https://api.upstox.com/v2/market-quote/quotes"
    headers = {"Accept": "application/json", "Authorization": f"Bearer {access_token}"}
    keys_list = list(stock_dict.values())
    key_to_name = {v:k for k,v in stock_dict.items()}
    results = []
    progress = st.progress(0)
    total = len(keys_list); done = 0
    for i in range(0, len(keys_list), 500):
        batch_keys = ",".join(keys_list[i:i+500])
        data = None
        for attempt in range(3):
            try:
                response = requests.get(url, headers=headers, params={"instrument_key": batch_keys}, timeout=15)
                if response.status_code == 401:
                    st.error("❌ Token expire! Naya token Dashboard pe dalo."); return pd.DataFrame()
                if response.status_code == 429:
                    time.sleep(5); continue
                if response.status_code != 200: break
                data = response.json().get("data", {}); break
            except: time.sleep(2)
        if not data: continue
        for key, info in data.items():
            done += 1; progress.progress(done/total)
            stock_name = key_to_name.get(key, info.get("symbol", key))
            ohlc = info.get("ohlc", {}); ltp = info.get("last_price",0) or 0
            prev_close = ohlc.get("close",0) or 0
            high = ohlc.get("high",0) or 0; low = ohlc.get("low",0) or 0
            vwap = info.get("average_price",0) or 0; volume = info.get("volume",0) or 0
            buy_qty = info.get("total_buy_quantity",0) or 0; sell_qty = info.get("total_sell_quantity",0) or 0
            if prev_close<=0 or low<=0 or high<=0 or volume < MIN_VOLUME: continue
            change_pct = ((ltp-prev_close)/prev_close)*100
            range_pct = ((high-low)/low)*100
            if range_pct < MIN_RANGE_PCT: continue
            vwap_diff_pct = ((ltp-vwap)/vwap)*100 if vwap>0 else 0
            bs_ratio = round(buy_qty/sell_qty,2) if sell_qty>0 else 99.99
            dist_from_high = ((high-ltp)/high)*100
            ema9=ema21=ema26=0; ema_status="OFF"; vol_spike=0
            ema_data = get_ema_data(access_token, key)
            if ema_data:
                ema9,ema21,ema26 = ema_data["EMA9"],ema_data["EMA21"],ema_data["EMA26"]
                if ema9>ema21>ema26: ema_status="BULLISH"
                elif ema9<ema21<ema26: ema_status="BEARISH"
                else: ema_status="MIXED"
                if ema_data["AvgCandleVol"]>0: vol_spike = round(ema_data["LastCandleVol"]/ema_data["AvgCandleVol"],2)
            above_vwap = ltp>vwap; ema_bull=(ema_status=="BULLISH"); ema_bear=(ema_status=="BEARISH")
            # REPO IMPACT LOGIC
            repo_tag = ""
            if is_repo:
                if stock_name in ["HDFCBANK","ICICIBANK","AXISBANK","KOTAKBANK","SBIN","PNB","BANKBARODA","CANBK"]:
                    repo_tag = "🟢 BANK FAYDA - Rate badha, Profit badhega" if change_pct>0 else "🔴 BANK - Rate badha phir bhi down?"
                elif stock_name in ["BAJFINANCE","BAJAJFINSV","CHOLAFIN","SHRIRAMFIN","M&MFIN","PFC","RECLTD"]:
                    repo_tag = "🟡 NBFC PRESSURE - Loan mehenga" if change_pct<0 else "🟢 NBFC - Pressure ke baad bhi up!"
                elif stock_name in ["DLF","GODREJPROP","OBEROIRLTY"]:
                    repo_tag = "🟡 REALTY PRESSURE - EMI mehenga" if change_pct<0 else "🟢 REALTY - Pressure me bhi up!"
                elif stock_name in ["MARUTI","TATAMOTORS","M&M","HEROMOTOCO"]:
                    repo_tag = "🟡 AUTO PRESSURE - Car Loan mehenga" if change_pct<0 else "🟢 AUTO - Pressure me bhi up!"
            if above_vwap and ema_bull and bs_ratio>=1.2 and dist_from_high<=0.5: signal="STRONG BULLISH (Breakout)"
            elif above_vwap and ema_bull: signal="BULLISH (EMA Aligned)"
            elif (not above_vwap) and ema_bear and bs_ratio<=0.8: signal="STRONG BEARISH"
            elif (not above_vwap) and ema_bear: signal="BEARISH (EMA Aligned)"
            elif above_vwap: signal="Bullish (VWAP Only)"
            elif ema_bull: signal="Bullish (EMA Only)"
            else: signal="Bearish"
            row = {"Stock":stock_name,"LTP":round(ltp,2),"Chg_%":round(change_pct,2),"Range_%":round(range_pct,2),"VWAP_Diff_%":round(vwap_diff_pct,2),"EMA9":ema9,"EMA21":ema21,"EMA26":ema26,"EMA":ema_status,"Buy/Sell":bs_ratio,"From_High_%":round(dist_from_high,2),"VolSpike":vol_spike,"Volume":volume,"Signal":signal}
            if is_repo: row["Repo Impact"] = repo_tag
            results.append(row)
    df = pd.DataFrame(results)
    if not df.empty: df = df.sort_values(by="Range_%", ascending=False)
    return df

# ================= BANK NIFTY METER - UPAR HI =================
st.subheader("🏦 BANK NIFTY METER - Aaj Bank Kaisa Hai?")
bank_data = get_quotes_simple(UPSTOX_TOKEN, BANK_METER_STOCKS)
if bank_data:
    avg_chg = sum([v["Chg_%"] for v in bank_data.values()]) / len(bank_data)
    green_count = sum(1 for v in bank_data.values() if v["Chg_%"]>0)
    if avg_chg >= 0.5 and green_count>=4:
        st.success(f"🟢 BANK STRONG HAI! Avg: +{avg_chg:.2f}% | {green_count}/5 Bank Green | Nifty UP jaane ke 80% Chance!")
    elif avg_chg <= -0.5 and green_count<=1:
        st.error(f"🔴 BANK WEAK HAI! Avg: {avg_chg:.2f}% | {green_count}/5 Bank Green | Nifty DOWN jaane ke 80% Chance! Aaj Buy me sambhal ke!")
    else:
        st.warning(f"🟡 BANK MIXED HAI! Avg: {avg_chg:.2f}% | {green_count}/5 Bank Green | Nifty Sideways rahegi, Bada Trade mat lo!")
    cols_m = st.columns(5)
    for idx, (name, vals) in enumerate(bank_data.items()):
        with cols_m[idx]:
            color = "🟢" if vals["Chg_%"]>0 else "🔴"
            st.metric(f"{color} {name}", f"Rs.{vals['LTP']}", f"{vals['Chg_%']}%")
else:
    st.info("Bank Meter load ho raha hai...")

# ================= SECTOR BUTTONS =================
st.subheader("📊 MARKETS - Sector Chuno")
if 'selected_sector' not in st.session_state:
    st.session_state.selected_sector = "🔥 REPO IMPACT (Naya)"
cols = st.columns(3)
for i, sec_name in enumerate(SECTORS.keys()):
    with cols[i % 3]:
        is_active = (sec_name == st.session_state.selected_sector)
        label = f"✅ {sec_name} ({len(SECTORS[sec_name])})" if is_active else f"📁 {sec_name} ({len(SECTORS[sec_name])})"
        if st.button(label, key=f"sec_{sec_name}", use_container_width=True):
            st.session_state.selected_sector = sec_name
            st.rerun()
selected = st.session_state.selected_sector
st.info(f"👉 Abhi Khula Hai: **{selected}**")
if selected == "🔥 REPO IMPACT (Naya)":
    st.info("💡 Ye Naya hai! Repo Rate 6% ka sabse zyada asar inhi Stock pe hai - Bank ko Fayda, NBFC/Realty/Auto ko Pressure!")

if not is_market_open():
    st.warning(f"⚠️ Market band hai | IST: {now_ist().strftime('%I:%M:%S %p IST')}")
else:
    st.success(f"🟢 Market KHULA Hai | IST: {now_ist().strftime('%I:%M:%S %p IST')}")

tick_placeholder = st.empty()
tick_placeholder.info(f"⚡ LIVE TICK: {now_ist().strftime('%I:%M:%S %p IST')} | Sector: {selected} | Auto Tick: {'ON' if AUTO_REFRESH else 'OFF'}")

col1, col2 = st.columns([3,1])
with col1:
    scan_clicked = st.button(f"🔍 SCAN KARO - {selected}", use_container_width=True)
with col2:
    all_scan = st.button("🌐 ALL SECTOR SCAN", use_container_width=True)

if AUTO_REFRESH and not scan_clicked and not all_scan:
    if 'auto_started' not in st.session_state:
        st.session_state.auto_started = True
        scan_clicked = True

if scan_clicked:
    is_repo = (selected == "🔥 REPO IMPACT (Naya)")
    stocks_to_scan = SECTORS[selected]
    df_result = get_pro_market_scan(UPSTOX_TOKEN, stocks_to_scan, is_repo=is_repo)
    if not df_result.empty:
        def color_signal(val):
            if "STRONG BULLISH" in val: return "background-color: green; color: white; font-weight: bold"
            if "STRONG BEARISH" in val: return "background-color: red; color: white; font-weight: bold"
            if "BULLISH" in val: return "background-color: #d4edda"
            if "BEARISH" in val: return "background-color: #f8d7da"
            return ""
        st.dataframe(df_result.style.map(color_signal, subset=['Signal']), use_container_width=True, height=600)
        strong = df_result[df_result["Signal"].str.contains("STRONG BULLISH")]
        if not strong.empty:
            st.balloons()
            st.error(f"🚨 TOPU ALERT! {len(strong)} STRONG BULLISH Mila in {selected}!")
            for _, r in strong.iterrows():
                extra = f" | {r.get('Repo Impact','')}" if is_repo else ""
                st.write(f"🔥 **{r['Stock']}** - {r['Signal']} @ Rs.{r['LTP']} | Range {r['Range_%']}% | EMA {r['EMA']} | Buy/Sell {r['Buy/Sell']}{extra}")
                send_telegram(f"🚨 STRONG BULLISH: {r['Stock']} ({selected}) @ {r['LTP']} | Range {r['Range_%']}% | EMA {r['EMA']} | Buy/Sell {r['Buy/Sell']}{extra} | Time {now_ist().strftime('%I:%M:%S %p IST')}")
        else:
            st.info(f"{selected} me abhi koi STRONG BULLISH nahi hai.")
        csv = df_result.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Data Download Karo (CSV)", csv, f"topu_{selected}_{now_ist().strftime('%Y%m%d_%H%M')}.csv", "text/csv")
    else:
        st.warning("Abhi koi stock filter ko poora nahi kar raha - Left se Range % kam karke try karo!")

if AUTO_REFRESH:
    st.success(f"⚡ LIVE TICK-TICK ON | Agla Tick {REFRESH_SEC} Sec me | IST: {now_ist().strftime('%I:%M:%S %p')}")
    time.sleep(REFRESH_SEC)
    st.rerun()
