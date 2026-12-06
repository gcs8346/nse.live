import streamlit as st
import pandas as pd
import requests
import time
import base64
import streamlit.components.v1 as components
from datetime import datetime, time as dtime, timezone, timedelta
from urllib.parse import quote

IST = timezone(timedelta(hours=5, minutes=30))
def now_ist():
    return datetime.now(IST)

st.set_page_config(page_title="TOPU SCANNER - FULL FINAL", layout="wide")
st.title("TOPU SCANNER - FULL FINAL")
ist_now_full = now_ist().strftime("%d %b %Y, %I:%M:%S %p IST")
st.caption("Bank Meter + Repo Impact + Telegram + Sound | IST: " + ist_now_full)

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
AUTO_REFRESH = st.sidebar.checkbox("Live Tick-Tick ON (Har 5 Sec)", value=True)
REFRESH_SEC = st.sidebar.slider("Tick Speed (Sec)", 3, 15, 5, 1)
INTERVAL = st.sidebar.selectbox("EMA Candle Interval", ["1minute", "5minute", "15minute"], index=1)
MIN_RANGE_PCT = st.sidebar.slider("Min Range %", 0.5, 5.0, 1.5, 0.1)
MIN_VOLUME = st.sidebar.number_input("Min Volume", value=100000, step=10000)
ist_now_short = now_ist().strftime("%I:%M:%S %p")
st.sidebar.success("IST: " + ist_now_short + " | Repo Rate: 6.0% (RBI 4 Dec)")

st.sidebar.markdown("---")
st.sidebar.subheader("TELEGRAM CHECK")
if st.sidebar.button("TELEGRAM TEST KARO", use_container_width=True):
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        st.sidebar.error("Pehle Token + Chat ID dalo!")
    else:
        try:
            url = "https://api.telegram.org/bot" + TELEGRAM_TOKEN + "/sendMessage"
            r = requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": "TOPU SCANNER - Telegram Connected! Bank Meter + Repo Impact + Sound ON hai!"}, timeout=10)
            if r.status_code == 200:
                st.sidebar.success("Telegram aa gaya! Phone check kar!")
            else:
                st.sidebar.error("Fail: " + str(r.text[:200]))
        except Exception as e:
            st.sidebar.error("Error: " + str(e))

st.sidebar.markdown("---")
st.sidebar.subheader("ALERT SOUND")
SOUND_CHOICE = st.sidebar.selectbox("Kaunsi Sound bajegi?", ["TOPU SPECIAL (Mera Unique)", "SIREN (Police jaisa)", "BELL (Mandir jaisa)", "BEEP-BEEP (Fast)", "SOUND OFF"])
UPLOADED_SOUND = st.sidebar.file_uploader("Apni Sound lagao (MP3)", type=["mp3", "wav"])
SOUND_URL = ""
if UPLOADED_SOUND:
    audio_bytes = UPLOADED_SOUND.read()
    b64 = base64.b64encode(audio_bytes).decode()
    SOUND_URL = "data:audio/mp3;base64," + b64
    st.sidebar.success("Teri apni Sound lag gayi!")

def play_alert_sound(choice):
    if SOUND_URL:
        components.html("<audio autoplay><source src=\"" + SOUND_URL + "\" type=\"audio/mp3\"></audio>", height=0)
        return
    js_code = ""
    if choice == "TOPU SPECIAL (Mera Unique)":
        js_code = "<script>var ctx = new (window.AudioContext || window.webkitAudioContext)();function beep(f,s,d){var o=ctx.createOscillator();var g=ctx.createGain();o.connect(g);g.connect(ctx.destination);o.frequency.value=f;o.type='square';g.gain.setValueAtTime(0.3,ctx.currentTime+s);g.gain.exponentialRampToValueAtTime(0.01,ctx.currentTime+s+d);o.start(ctx.currentTime+s);o.stop(ctx.currentTime+s+d);}beep(880,0,0.2);beep(880,0.3,0.2);beep(1320,0.6,0.4);beep(1760,1.0,0.5);</script>"
    elif choice == "SIREN (Police jaisa)":
        js_code = "<script>var ctx=new (window.AudioContext||window.webkitAudioContext)();var o=ctx.createOscillator();var g=ctx.createGain();o.connect(g);g.connect(ctx.destination);o.type='sawtooth';o.frequency.setValueAtTime(400,ctx.currentTime);o.frequency.linearRampToValueAtTime(1200,ctx.currentTime+0.5);o.frequency.linearRampToValueAtTime(400,ctx.currentTime+1.0);o.frequency.linearRampToValueAtTime(1200,ctx.currentTime+1.5);g.gain.setValueAtTime(0.2,ctx.currentTime);o.start();o.stop(ctx.currentTime+1.6);</script>"
    elif choice == "BELL (Mandir jaisa)":
        js_code = "<script>var ctx=new (window.AudioContext||window.webkitAudioContext)();function bell(f,s){var o=ctx.createOscillator();var g=ctx.createGain();o.connect(g);g.connect(ctx.destination);o.frequency.value=f;o.type='sine';g.gain.setValueAtTime(0.4,ctx.currentTime+s);g.gain.exponentialRampToValueAtTime(0.01,ctx.currentTime+s+1.0);o.start(ctx.currentTime+s);o.stop(ctx.currentTime+s+1.0);}bell(1046,0);bell(1568,0.1);bell(2093,0.2);</script>"
    elif choice == "BEEP-BEEP (Fast)":
        js_code = "<script>var ctx=new (window.AudioContext||window.webkitAudioContext)();function beep(s){var o=ctx.createOscillator();var g=ctx.createGain();o.connect(g);g.connect(ctx.destination);o.frequency.value=1000;g.gain.setValueAtTime(0.3,ctx.currentTime+s);g.gain.exponentialRampToValueAtTime(0.01,ctx.currentTime+s+0.15);o.start(ctx.currentTime+s);o.stop(ctx.currentTime+s+0.15);}beep(0);beep(0.2);beep(0.4);beep(0.6);beep(0.8);</script>"
    if js_code:
        components.html(js_code, height=0)

if st.sidebar.button("SOUND TEST KARO", use_container_width=True):
    play_alert_sound(SOUND_CHOICE)
    st.sidebar.success("Baji? Wahi select rakho!")

if not UPSTOX_TOKEN:
    st.warning("Pehle Left Side me Upstox Token dalo!")
    st.stop()

REPO_SECTOR = {
    "HDFCBANK":"NSE_EQ|INE040A01034", "ICICIBANK":"NSE_EQ|INE090A01021", "AXISBANK":"NSE_EQ|INE238A01034",
    "KOTAKBANK":"NSE_EQ|INE237A01028", "SBIN":"NSE_EQ|INE062A01020", "PNB":"NSE_EQ|INE608A01012",
    "BANKBARODA":"NSE_EQ|INE028A01039", "CANBK":"NSE_EQ|INE476A01014",
    "BAJFINANCE":"NSE_EQ|INE296A01024", "BAJAJFINSV":"NSE_EQ|INE918I01026", "CHOLAFIN":"NSE_EQ|INE121A01024",
    "SHRIRAMFIN":"NSE_EQ|INE721A01013", "M&MFIN":"NSE_EQ|INE774D01024", "PFC":"NSE_EQ|INE134E01011", "RECLTD":"NSE_EQ|INE020B01018",
    "DLF":"NSE_EQ|INE271C01023", "GODREJPROP":"NSE_EQ|INE484J01027", "OBEROIRLTY":"NSE_EQ|INE093I01010",
    "MARUTI":"NSE_EQ|INE585B01010", "TATAMOTORS":"NSE_EQ|INE155A01022", "M&M":"NSE_EQ|INE101A01026", "HEROMOTOCO":"NSE_EQ|INE472A01039"
}
BANK_METER_STOCKS = {"HDFCBANK":"NSE_EQ|INE040A01034","ICICIBANK":"NSE_EQ|INE090A01021","AXISBANK":"NSE_EQ|INE238A01034","KOTAKBANK":"NSE_EQ|INE237A01028","SBIN":"NSE_EQ|INE062A01020"}

SECTORS = {
    "REPO IMPACT (Naya)": REPO_SECTOR,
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
# ===== PRO TOP-5 - NIFTY 200 - ALAG SECTION =====
PRO_LIST = [
"RELIANCE.NS","TCS.NS","HDFCBANK.NS","INFY.NS","ICICIBANK.NS","SBIN.NS","BHARTIARTL.NS","ITC.NS","LT.NS","HINDUNILVR.NS",
"AXISBANK.NS","KOTAKBANK.NS","BAJFINANCE.NS","ASIANPAINT.NS","MARUTI.NS","TITAN.NS","SUNPHARMA.NS","TATAMOTORS.NS","TATASTEEL.NS","JSWSTEEL.NS",
"HINDALCO.NS","COALINDIA.NS","NTPC.NS","POWERGRID.NS","ONGC.NS","BPCL.NS","IOC.NS","ADANIENT.NS","ADANIPORTS.NS","ULTRACEMCO.NS",
"GRASIM.NS","HDFCLIFE.NS","SBILIFE.NS","BAJAJFINSV.NS","BAJAJ-AUTO.NS","EICHERMOT.NS","HEROMOTOCO.NS","M&M.NS","TVSMOTOR.NS","ASHOKLEY.NS",
"DRREDDY.NS","CIPLA.NS","DIVISLAB.NS","APOLLOHOSP.NS","LUPIN.NS","ZYDUSLIFE.NS","TORNTPHARM.NS","AUROPHARMA.NS","ALKEM.NS","IPCALAB.NS",
"WIPRO.NS","HCLTECH.NS","TECHM.NS","LTIM.NS","PERSISTENT.NS","COFORGE.NS","MPHASIS.NS","TATACONSUM.NS","NESTLEIND.NS","BRITANNIA.NS",
"DABUR.NS","GODREJCP.NS","MARICO.NS","COLPAL.NS","UBL.NS","PIDILITIND.NS","BERGEPAINT.NS","HAVELLS.NS","VOLTAS.NS","DIXON.NS",
"AMBUJACEM.NS","SHREECEM.NS","ACC.NS","DLF.NS","GODREJPROP.NS","OBEROIRLTY.NS","PRESTIGE.NS","PHOENIXLTD.NS","INDUSINDBK.NS","FEDERALBNK.NS",
"PNB.NS","BANKBARODA.NS","CANBK.NS","UNIONBANK.NS","IDFCFIRSTB.NS","AUBANK.NS","SHRIRAMFIN.NS","CHOLAFIN.NS","MUTHOOTFIN.NS","PFC.NS",
"RECLTD.NS","IRFC.NS","HAL.NS","BEL.NS","BDL.NS","MAZAGON.NS","COCHINSHIP.NS","RVNL.NS","IRCON.NS","NBCC.NS",
"NHPC.NS","SJVN.NS","TATAPOWER.NS","ADANIGREEN.NS","ADANIENSOL.NS","TORNTPOWER.NS","JSWENERGY.NS","GAIL.NS","PETRONET.NS","IGL.NS",
"JINDALSTEL.NS","SAIL.NS","NMDC.NS","VEDL.NS","HINDCOPPER.NS","NATIONALUM.NS","TATAELXSI.NS","KPITTECH.NS","TATASTEEL.NS","TATACOMM.NS",
"JIOFIN.NS","ZOMATO.NS","PAYTM.NS","NYKAA.NS","DMART.NS","TRENT.NS","VBL.NS","JUBLFOOD.NS","DEVYANI.NS","TITAGARH.NS",
"CGPOWER.NS","SUZLON.NS","INOXWIND.NS","TATATECH.NS","IDEA.NS","CONCOR.NS","IRCTC.NS","BEML.NS","KPIL.NS","KALYANKJIL.NS"
]

def get_pro_top5_scan():
    try:
        syms = [s.replace(".NS","") for s in PRO_LIST]
        # FIX 1 - ISIN wala sahi key
        ALL_MAP = {}
        for d in SECTORS.values(): ALL_MAP.update(d)
        # Ulta map - ISIN se naam dhoondhne ke liye
        REV_MAP = {v:k for k,v in ALL_MAP.items()}
        keys = ",".join([ALL_MAP[s] for s in syms if s in ALL_MAP])
        headers = {"Authorization": f"Bearer {UPSTOX_TOKEN}", "Accept": "application/json"}
        url = f"https://api.upstox.com/v2/market-quote/quotes?instrument_key={keys}"
        r = requests.get(url, headers=headers, timeout=25)
        data = r.json().get("data", {})
        out = []
        for k, v in data.items():
            try:
                # FIX 2 - ISIN se sahi naam lao, warna INE... dikhega
                sym = REV_MAP.get(k, k.split("|")[-1])
                ltp = float(v.get("last_price", 0))
                prev = float(v.get("ohlc", {}).get("close", ltp))
                if ltp == 0 or prev == 0: continue
                rng = round(((ltp-prev)/prev)*100, 2)
                # FIX 3 - GREEN / RED saaf dikhega
                out.append({"Stock": sym, "LTP": round(ltp,2), "Chg_%": rng, "Signal": "🟢 UP" if rng>0 else "🔴 DOWN"})
            except: continue
        df = pd.DataFrame(out)
        if not df.empty:
            df = df.sort_values(by="Chg_%", ascending=False)
        return df
    except:
        return pd.DataFrame()
def is_market_open():
    now = now_ist()
    if now.weekday() >= 5:
        return False
    return dtime(9,15) <= now.time() <= dtime(15,30)

def send_telegram(msg):
    if not ENABLE_TELEGRAM or not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        return
    try:
        url = "https://api.telegram.org/bot" + TELEGRAM_TOKEN + "/sendMessage"
        requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": msg, "disable_notification": False}, timeout=10)
    except:
        pass

_ema_cache = {}
def get_ema_data(access_token, instrument_key):
    now_ts = time.time()
    if instrument_key in _ema_cache:
        ct, cd = _ema_cache[instrument_key]
        if now_ts - ct < 60:
            return cd
    encoded_key = quote(instrument_key, safe="")
    url = "https://api.upstox.com/v2/historical-candle/intraday/" + encoded_key + "/" + INTERVAL
    headers = {"Accept": "application/json", "Authorization": "Bearer " + access_token}
    try:
        resp = requests.get(url, headers=headers, timeout=15)
        if resp.status_code != 200:
            return None
        candles = resp.json().get("data", {}).get("candles", [])
        if len(candles) < 10:
            return None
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
    except:
        return None

def get_quotes_simple(access_token, stock_dict):
    url = "https://api.upstox.com/v2/market-quote/quotes"
    headers = {"Accept": "application/json", "Authorization": "Bearer " + access_token}
    keys_list = list(stock_dict.values())
    key_to_name = {v:k for k,v in stock_dict.items()}
    out = {}
    for i in range(0, len(keys_list), 500):
        batch_keys = ",".join(keys_list[i:i+500])
        try:
            response = requests.get(url, headers=headers, params={"instrument_key": batch_keys}, timeout=15)
            if response.status_code != 200:
                continue
            data = response.json().get("data", {})
            for key, info in data.items():
                stock_name = key_to_name.get(key, key)
                ohlc = info.get("ohlc", {})
                ltp = info.get("last_price",0) or 0
                prev_close = ohlc.get("close",0) or 0
                if prev_close>0:
                    chg = round(((ltp-prev_close)/prev_close)*100,2)
                    out[stock_name] = {"LTP": round(ltp,2), "Chg_%": chg}
        except:
            pass
    return out

def get_pro_market_scan(access_token, stock_dict, is_repo=False):
    url = "https://api.upstox.com/v2/market-quote/quotes"
    headers = {"Accept": "application/json", "Authorization": "Bearer " + access_token}
    keys_list = list(stock_dict.values())
    key_to_name = {v:k for k,v in stock_dict.items()}
    results = []
    progress = st.progress(0)
    total = len(keys_list)
    done = 0
    for i in range(0, len(keys_list), 500):
        batch_keys = ",".join(keys_list[i:i+500])
        data = None
        for attempt in range(3):
            try:
                response = requests.get(url, headers=headers, params={"instrument_key": batch_keys}, timeout=15)
                if response.status_code == 401:
                    st.error("Token expire! Naya token Dashboard pe dalo.")
                    return pd.DataFrame()
                if response.status_code == 429:
                    time.sleep(5)
                    continue
                if response.status_code != 200:
                    break
                data = response.json().get("data", {})
                break
            except:
                time.sleep(2)
        if not data:
            continue
        for key, info in data.items():
            done += 1
            progress.progress(done/total)
            stock_name = key_to_name.get(key, info.get("symbol", key))
            ohlc = info.get("ohlc", {})
            ltp = info.get("last_price",0) or 0
            prev_close = ohlc.get("close",0) or 0
            high = ohlc.get("high",0) or 0
            low = ohlc.get("low",0) or 0
            vwap = info.get("average_price",0) or 0
            volume = info.get("volume",0) or 0
            buy_qty = info.get("total_buy_quantity",0) or 0
            sell_qty = info.get("total_sell_quantity",0) or 0
            if prev_close<=0 or low<=0 or high<=0 or volume < MIN_VOLUME:
                continue
            change_pct = ((ltp-prev_close)/prev_close)*100
            range_pct = ((high-low)/low)*100
            if range_pct < MIN_RANGE_PCT:
                continue
            vwap_diff_pct = ((ltp-vwap)/vwap)*100 if vwap>0 else 0
            bs_ratio = round(buy_qty/sell_qty,2) if sell_qty>0 else 99.99
            dist_from_high = ((high-ltp)/high)*100
            ema9=ema21=ema26=0
            ema_status="OFF"
            vol_spike=0
            ema_data = get_ema_data(access_token, key)
            if ema_data:
                ema9,ema21,ema26 = ema_data["EMA9"],ema_data["EMA21"],ema_data["EMA26"]
                if ema9>ema21>ema26:
                    ema_status="BULLISH"
                elif ema9<ema21<ema26:
                    ema_status="BEARISH"
                else:
                    ema_status="MIXED"
                if ema_data["AvgCandleVol"]>0:
                    vol_spike = round(ema_data["LastCandleVol"]/ema_data["AvgCandleVol"],2)
            above_vwap = ltp>vwap
            ema_bull=(ema_status=="BULLISH")
            ema_bear=(ema_status=="BEARISH")
            repo_tag = ""
            if is_repo:
                if stock_name in ["HDFCBANK","ICICIBANK","AXISBANK","KOTAKBANK","SBIN","PNB","BANKBARODA","CANBK"]:
                    if change_pct>0:
                        repo_tag = "BANK FAYDA - Rate badha, Profit badhega"
                    else:
                        repo_tag = "BANK - Rate badha phir bhi down?"
                elif stock_name in ["BAJFINANCE","BAJAJFINSV","CHOLAFIN","SHRIRAMFIN","M&MFIN","PFC","RECLTD"]:
                    if change_pct<0:
                        repo_tag = "NBFC PRESSURE - Loan mehenga"
                    else:
                        repo_tag = "NBFC - Pressure ke baad bhi up!"
                elif stock_name in ["DLF","GODREJPROP","OBEROIRLTY"]:
                    if change_pct<0:
                        repo_tag = "REALTY PRESSURE - EMI mehenga"
                    else:
                        repo_tag = "REALTY - Pressure me bhi up!"
                elif stock_name in ["MARUTI","TATAMOTORS","M&M","HEROMOTOCO"]:
                    if change_pct<0:
                        repo_tag = "AUTO PRESSURE - Car Loan mehenga"
                    else:
                        repo_tag = "AUTO - Pressure me bhi up!"
            if above_vwap and ema_bull and bs_ratio>=1.2 and dist_from_high<=0.5:
                signal="STRONG BULLISH (Breakout)"
            elif above_vwap and ema_bull:
                signal="BULLISH (EMA Aligned)"
            elif (not above_vwap) and ema_bear and bs_ratio<=0.8:
                signal="STRONG BEARISH"
            elif (not above_vwap) and ema_bear:
                signal="BEARISH (EMA Aligned)"
            elif above_vwap:
                signal="Bullish (VWAP Only)"
            elif ema_bull:
                signal="Bullish (EMA Only)"
            else:
                signal="Bearish"
            row = {"Stock":stock_name,"LTP":round(ltp,2),"Chg_%":round(change_pct,2),"Range_%":round(range_pct,2),"VWAP_Diff_%":round(vwap_diff_pct,2),"EMA9":ema9,"EMA21":ema21,"EMA26":ema26,"EMA":ema_status,"Buy/Sell":bs_ratio,"From_High_%":round(dist_from_high,2),"VolSpike":vol_spike,"Volume":volume,"Signal":signal}
            if is_repo:
                row["Repo Impact"] = repo_tag
            results.append(row)
    df = pd.DataFrame(results)
    if not df.empty:
        df = df.sort_values(by="Range_%", ascending=False)
    return df
# ===== FIX - BANK_METER WAPAS =====
BANK_METER = {
 "HDFCBANK":"NSE_EQ|INE040A01034",
 "ICICIBANK":"NSE_EQ|INE090A01021",
 "AXISBANK":"NSE_EQ|INE238A01034",
 "KOTAKBANK":"NSE_EQ|INE237A01028",
 "SBIN":"NSE_EQ|INE062A01020"
}
# ===== FIX END =====
# ===== PART-3 START =====
# BANK METER
st.subheader("BANK NIFTY METER")
bank_data = get_quotes_simple(
 UPSTOX_TOKEN, BANK_METER
)
if bank_data:
    total = 0
    green = 0
    for v in bank_data.values():
        total = total + v["Chg_%"]
        if v["Chg_%"] > 0:
            green = green + 1
    avg = total / len(bank_data)
    avg_s = str(round(avg,2))
    if avg >= 0.5 and green >= 4:
        st.success(
         "BANK STRONG! Avg +" + avg_s +
         "% | " + str(green) + "/5 Green"
        )
    elif avg <= -0.5 and green <= 1:
        st.error(
         "BANK WEAK! Avg " + avg_s +
         "% | " + str(green) + "/5 Green"
        )
    else:
        st.warning(
         "BANK MIXED! Avg " + avg_s +
         "% | " + str(green) + "/5 Green"
        )
    cols_m = st.columns(5)
    i = 0
    for name, vals in bank_data.items():
        with cols_m[i]:
            st.metric(
             name,
             "Rs." + str(vals["LTP"]),
             str(vals["Chg_%"]) + "%"
            )
        i = i + 1
else:
    st.info("Bank Meter load ho raha...")

# SECTOR BUTTONS
st.subheader("MARKETS - Sector Chuno")
if 'selected_sector' not in st.session_state:
    st.session_state.selected_sector = "REPO IMPACT (Naya)"
cols = st.columns(3)
i = 0
for sec_name in SECTORS.keys():
    with cols[i % 3]:
        is_active = False
        if sec_name == st.session_state.selected_sector:
            is_active = True
        if is_active:
            label = "SELECTED " + sec_name
        else:
            label = sec_name
        label = label + " (" + str(len(SECTORS[sec_name])) + ")"
        if st.button(label, key="sec_" + sec_name):
            st.session_state.selected_sector = sec_name
            st.rerun()
    i = i + 1

selected = st.session_state.selected_sector
st.info("Abhi Khula Hai: " + selected)

ist_str = now_ist().strftime("%I:%M:%S %p IST")
if not is_market_open():
    st.warning("Market band hai | IST: " + ist_str)
else:
    st.success("Market KHULA Hai | IST: " + ist_str)

col1, col2 = st.columns([2,1])
with col1:
    scan_clicked = st.button(
     "SCAN KARO - " + selected
    )
with col2:
    all_scan = st.button("ALL SECTOR SCAN")

if AUTO_REFRESH:
    if not scan_clicked:
        if not all_scan:
            if 'auto_started' not in st.session_state:
                st.session_state.auto_started = True
                scan_clicked = True

if scan_clicked:
    is_repo = False
    if selected == "REPO IMPACT (Naya)":
        is_repo = True
    stocks = SECTORS[selected]
    df_result = get_pro_market_scan(
     UPSTOX_TOKEN, stocks, is_repo
    )
    if not df_result.empty:
        def color_signal(val):
            if "STRONG BULLISH" in val:
                return "background-color: green; color: white"
            if "STRONG BEARISH" in val:
                return "background-color: red; color: white"
            if "BULLISH" in val:
                return "background-color: #d4edda"
            if "BEARISH" in val:
                return "background-color: #f8d7da"
            return ""
        st.subheader("TOP 5 - AAJ KE MAIN STOCKS")
        st.dataframe(df_result.head(5), use_container_width=True)
        st.write("Top-5 upar dikh raha hai")   
        st.dataframe(
         df_result.style.map(
          color_signal, subset=['Signal']
        )
       ) 
if AUTO_REFRESH:
    if not scan_clicked:
        if not all_scan:
            if 'auto_started' not in st.session_state:
                st.session_state.auto_started = True
                scan_clicked = True

if scan_clicked:
    is_repo = False
    if selected == "REPO IMPACT (Naya)":
        is_repo = True
    stocks = SECTORS[selected]
    df_result = get_pro_market_scan(
     UPSTOX_TOKEN, stocks, is_repo
    )
    if not df_result.empty:
        def color_signal(val):
            if "STRONG BULLISH" in val:
                return "background-color: green; color: white"
            if "STRONG BEARISH" in val:
                return "background-color: red; color: white"
            if "BULLISH" in val:
                return "background-color: #d4edda"
            if "BEARISH" in val:
                return "background-color: #f8d7da"
            return ""
        st.subheader("TOP 5 - AAJ KE MAIN STOCKS")
        st.dataframe(df_result.head(5), use_container_width=True)
        st.write("Top-5 upar dikh raha hai")   
        st.dataframe(
         df_result.style.map(
          color_signal, subset=['Signal']
         ), use_container_width=True
        )
        strong = df_result[
         df_result["Signal"].str.contains(
          "STRONG BULLISH"
         )
        ]
        if not strong.empty:
            st.balloons()
            play_alert_sound(SOUND_CHOICE)
            st.error(
             "TOPU ALERT! " +
             str(len(strong)) +
             " STRONG BULLISH in " + selected
            )
            for _, r in strong.iterrows():
                extra = ""
                if is_repo:
                    extra = " | " + str(
                     r.get("Repo Impact","")
                    )
                st.write(
                 "Stock: " + str(r["Stock"]) +
                 " @ Rs." + str(r["LTP"]) +
                 " | Range " + str(r["Range_%"]) +
                 "% | EMA " + str(r["EMA"]) +
                 extra
                )
                t_str = now_ist().strftime(
                 "%I:%M:%S %p IST"
                )
                tele = "STRONG BULLISH: "
                tele = tele + str(r["Stock"])
                tele = tele + " @ " + str(r["LTP"])
                tele = tele + " | Time " + t_str
                send_telegram(tele)
        else:
            st.info(
             selected +
             " me koi STRONG BULLISH nahi"
            )
        csv = df_result.to_csv(index=False)
        csv = csv.encode('utf-8')
        csv_name = "topu_" + selected + ".csv"
        st.download_button(
         "Data Download Karo",
         csv, csv_name, "text/csv"
        )
    else:
        st.warning("Koi stock filter me nahi aaya")

if AUTO_REFRESH:
    ist2 = now_ist().strftime("%I:%M:%S %p")
    st.success(
     "LIVE ON | Agla Tick " +
     str(REFRESH_SEC) + " Sec | IST: " + ist2
    )
    time.sleep(REFRESH_SEC)
    st.rerun()
# ===== PART-3 END =====
