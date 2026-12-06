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

# ===== NAYA SYSTEM - EK HI 500 WALI LIST =====
# Ab saare sector isi ek list se banenge, alag-alag list nahi hai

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
"JINDALSTEL.NS","SAIL.NS","NMDC.NS","VEDL.NS","HINDCOPPER.NS","NATIONALUM.NS","TATAELXSI.NS","KPITTECH.NS","TATACOMM.NS","JIOFIN.NS",
"ZOMATO.NS","PAYTM.NS","NYKAA.NS","DMART.NS","TRENT.NS","VBL.NS","JUBLFOOD.NS","DEVYANI.NS","TITAGARH.NS","CGPOWER.NS",
"SUZLON.NS","INOXWIND.NS","TATATECH.NS","IDEA.NS","CONCOR.NS","IRCTC.NS","BEML.NS","KPIL.NS","KALYANKJIL.NS"
]

# SECTOR MAP - Sirf naam se kaun kis sector me hai, ISIN yahan nahi, ek hi jagah se aayega
SECTOR_MAP = {
    "HDFCBANK":"BANK", "ICICIBANK":"BANK", "AXISBANK":"BANK", "KOTAKBANK":"BANK", "SBIN":"BANK", "PNB":"BANK", "BANKBARODA":"BANK", "CANBK":"BANK", "UNIONBANK":"BANK", "INDUSINDBK":"BANK", "FEDERALBNK":"BANK", "IDFCFIRSTB":"BANK", "AUBANK":"BANK",
    "BAJFINANCE":"FINANCE", "BAJAJFINSV":"FINANCE", "CHOLAFIN":"FINANCE", "SHRIRAMFIN":"FINANCE", "MUTHOOTFIN":"FINANCE", "PFC":"FINANCE", "RECLTD":"FINANCE", "JIOFIN":"FINANCE",
    "MARUTI":"AUTO", "TATAMOTORS":"AUTO", "M&M":"AUTO", "BAJAJ-AUTO":"AUTO", "EICHERMOT":"AUTO", "HEROMOTOCO":"AUTO", "TVSMOTOR":"AUTO", "ASHOKLEY":"AUTO",
    "TCS":"IT", "INFY":"IT", "HCLTECH":"IT", "WIPRO":"IT", "TECHM":"IT", "LTIM":"IT", "PERSISTENT":"IT", "COFORGE":"IT", "MPHASIS":"IT", "TATAELXSI":"IT", "KPITTECH":"IT",
    "SUNPHARMA":"PHARMA", "CIPLA":"PHARMA", "DRREDDY":"PHARMA", "DIVISLAB":"PHARMA", "LUPIN":"PHARMA", "AUROPHARMA":"PHARMA", "ZYDUSLIFE":"PHARMA", "ALKEM":"PHARMA", "TORNTPHARM":"PHARMA", "IPCALAB":"PHARMA",
    "RELIANCE":"ENERGY", "NTPC":"ENERGY", "ONGC":"ENERGY", "POWERGRID":"ENERGY", "BPCL":"ENERGY", "IOC":"ENERGY", "GAIL":"ENERGY", "TATAPOWER":"ENERGY", "ADANIGREEN":"ENERGY", "JSWENERGY":"ENERGY",
    "TATASTEEL":"METAL", "JSWSTEEL":"METAL", "HINDALCO":"METAL", "VEDL":"METAL", "SAIL":"METAL", "JINDALSTEL":"METAL", "NMDC":"METAL",
    "HAL":"DEFENCE", "BEL":"DEFENCE", "BDL":"DEFENCE", "MAZAGON":"DEFENCE", "COCHINSHIP":"DEFENCE",
    "TITAN":"FMCG", "HINDUNILVR":"FMCG", "ITC":"FMCG", "NESTLEIND":"FMCG", "BRITANNIA":"FMCG", "DABUR":"FMCG", "TATACONSUM":"FMCG", "DMART":"FMCG", "TRENT":"FMCG", "VBL":"FMCG",
    "DLF":"REALTY", "GODREJPROP":"REALTY", "OBEROIRLTY":"REALTY", "PRESTIGE":"REALTY",
    "HDFCLIFE":"INSURANCE", "SBILIFE":"INSURANCE",
    "REPO IMPACT (Naya)": "REPO",
}
# REPO wale alag se
REPO_STOCKS = ["HDFCBANK","ICICIBANK","AXISBANK","KOTAKBANK","SBIN","PNB","BANKBARODA","CANBK","BAJFINANCE","BAJAJFINSV","CHOLAFIN","SHRIRAMFIN","M&MFIN","PFC","RECLTD","DLF","GODREJPROP","OBEROIRLTY","MARUTI","TATAMOTORS","M&M","HEROMOTOCO"]

BANK_METER_STOCKS = ["HDFCBANK","ICICIBANK","AXISBANK","KOTAKBANK","SBIN"]

# ===== Helper functions =====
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

# Upstox se ISIN lene ke liye - ek baar me sab
@st.cache_data(ttl=3600)
def get_all_instruments():
    # NSE_EQ ka master - yahan se ISIN milega, tujhe haath se nahi dalna
    try:
        url = "https://assets.upstox.com/market-quote/instruments/exchange/NSE.json.gz"
        import gzip, io
        r = requests.get(url, timeout=30)
        data = gzip.decompress(r.content).decode()
        import json
        j = json.loads(data)
        m = {}
        for x in j:
            if x.get("exchange")=="NSE_EQ" and x.get("tradingsymbol"):
                m[x["tradingsymbol"]] = x["instrument_key"]
        return m
    except:
        return {}

ALL_MAP = get_all_instruments()

def get_pro_top5_scan():
    try:
        syms = [s.replace(".NS","") for s in PRO_LIST]
        keys = ",".join([ALL_MAP[s] for s in syms if s in ALL_MAP])
        headers = {"Authorization": f"Bearer {UPSTOX_TOKEN}", "Accept": "application/json"}
        url = f"https://api.upstox.com/v2/market-quote/quotes?instrument_key={keys}"
        r = requests.get(url, headers=headers, timeout=25)
        data = r.json().get("data", {})
        out = []
        REV = {v:k for k,v in ALL_MAP.items()}
        for k, v in data.items():
            try:
                sym = REV.get(k, k.split("|")[-1])
                ltp = float(v.get("last_price", 0))
                prev = float(v.get("ohlc", {}).get("close", ltp))
                if ltp == 0 or prev == 0: continue
                rng = round(((ltp-prev)/prev)*100, 2)
                out.append({"Stock": sym, "LTP": round(ltp,2), "Chg_%": rng, "Signal": "🟢 UP" if rng>0 else "🔴 DOWN", "Sector": SECTOR_MAP.get(sym,"OTHER")})
            except: continue
        df = pd.DataFrame(out)
        if not df.empty:
            df = df.sort_values(by="Chg_%", ascending=False)
        return df
    except:
        return pd.DataFrame()

# ===== MAIN SCREEN =====
st.subheader("🔥 PRO TOP-5 - 500 me se sabse tez - SERIAL WISE")
df_top = get_pro_top5_scan()

if not df_top.empty:
    # TOP 5
    st.dataframe(df_top.head(5), use_container_width=True, hide_index=True)
    if len(df_top)>0 and df_top.iloc[0]["Chg_%"] > 2:
        play_alert_sound(SOUND_CHOICE)
        send_telegram(f"TOPU ALERT: {df_top.iloc[0]['Stock']} {df_top.iloc[0]['Chg_%']}% tez!")

    # ===== SECTOR WISE - SERIAL WISE =====
    st.markdown("---")
    st.subheader("📂 SECTOR WISE - Serial Wise (Tez wala upar)")
    sector_choice = st.selectbox("Sector Chuno", ["ALL (Sabhi 500)", "REPO IMPACT (Naya)", "BANK", "FINANCE", "AUTO", "IT", "PHARMA", "ENERGY", "METAL", "DEFENCE", "FMCG", "REALTY", "INSURANCE", "OTHER"])

    if sector_choice == "ALL (Sabhi 500)":
        df_show = df_top
    elif sector_choice == "REPO IMPACT (Naya)":
        df_show = df_top[df_top["Stock"].isin(REPO_STOCKS)]
    else:
        df_show = df_top[df_top["Sector"]==sector_choice]

    # SERIAL WISE SORT - Tez wala pehle
    df_show = df_show.sort_values(by="Chg_%", ascending=False)

    # BANK METER - Sirf BANK sector me, alag se nahi
    if sector_choice == "BANK":
        st.markdown("### 🏦 BANK METER - Sector ke andar hi")
        bank_df = df_top[df_top["Stock"].isin(BANK_METER_STOCKS)].sort_values(by="Chg_%", ascending=False)
        if not bank_df.empty:
            avg = bank_df["Chg_%"].mean()
            col1, col2, col3 = st.columns(3)
            col1.metric("Bank Avg Chg %", f"{avg:.2f}%")
            col2.metric("Sabse Tez Bank", f"{bank_df.iloc[0]['Stock']} {bank_df.iloc[0]['Chg_%']}%")
            col3.metric("Sabse Slow Bank", f"{bank_df.iloc[-1]['Stock']} {bank_df.iloc[-1]['Chg_%']}%")
            st.dataframe(bank_df, use_container_width=True, hide_index=True)
        st.markdown("---")

    st.write(f"Total: {len(df_show)} stocks - Serial wise tez se slow tak")
    st.dataframe(df_show, use_container_width=True, hide_index=True)

else:
    st.warning("Data nahi aaya - Token check kar ya Market band hai!")

if AUTO_REFRESH:
    time.sleep(REFRESH_SEC)
    st.rerun()
