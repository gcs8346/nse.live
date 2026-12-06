import streamlit as st
import pandas as pd
import requests
import time
import base64
import streamlit.components.v1 as components
from datetime import datetime, time as dtime, timezone, timedelta
from urllib.parse import quote
import gzip, io, json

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
st.sidebar.success("IST: " + now_ist().strftime("%I:%M:%S %p") + " | Repo Rate: 6.0% (RBI 4 Dec)")

st.sidebar.markdown("---")
st.sidebar.subheader("🔍 CODE CHECK")
CHECK_MODE = st.sidebar.checkbox("CHECK ON Karo (Problem dikhega)", value=True)

st.sidebar.markdown("---")
st.sidebar.subheader("TELEGRAM CHECK")
if st.sidebar.button("TELEGRAM TEST KARO", use_container_width=True):
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        st.sidebar.error("Pehle Token + Chat ID dalo!")
    else:
        try:
            url = "https://api.telegram.org/bot" + TELEGRAM_TOKEN + "/sendMessage"
            r = requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": "TOPU SCANNER - Telegram Connected!"}, timeout=10)
            if r.status_code == 200: st.sidebar.success("Telegram aa gaya!")
            else: st.sidebar.error("Fail: " + str(r.text[:200]))
        except Exception as e: st.sidebar.error("Error: " + str(e))

st.sidebar.markdown("---")
st.sidebar.subheader("ALERT SOUND")
SOUND_CHOICE = st.sidebar.selectbox("Kaunsi Sound bajegi?", ["TOPU SPECIAL (Mera Unique)", "SIREN (Police jaisa)", "BELL (Mandir jaisa)", "BEEP-BEEP (Fast)", "SOUND OFF"])
UPLOADED_SOUND = st.sidebar.file_uploader("Apni Sound lagao (MP3)", type=["mp3", "wav"])
SOUND_URL = ""
if UPLOADED_SOUND:
    b64 = base64.b64encode(UPLOADED_SOUND.read()).decode()
    SOUND_URL = "data:audio/mp3;base64," + b64
    st.sidebar.success("Teri apni Sound lag gayi!")

def play_alert_sound(choice):
    if SOUND_URL:
        components.html("<audio autoplay><source src=\"" + SOUND_URL + "\" type=\"audio/mp3\"></audio>", height=0)
        return
    js = ""
    if choice == "TOPU SPECIAL (Mera Unique)":
        js = "<script>var ctx=new (window.AudioContext||window.webkitAudioContext)();function beep(f,s,d){var o=ctx.createOscillator();var g=ctx.createGain();o.connect(g);g.connect(ctx.destination);o.frequency.value=f;o.type='square';g.gain.setValueAtTime(0.3,ctx.currentTime+s);g.gain.exponentialRampToValueAtTime(0.01,ctx.currentTime+s+d);o.start(ctx.currentTime+s);o.stop(ctx.currentTime+s+d);}beep(880,0,0.2);beep(880,0.3,0.2);beep(1320,0.6,0.4);beep(1760,1.0,0.5);</script>"
    elif choice == "SIREN (Police jaisa)":
        js = "<script>var ctx=new (window.AudioContext||window.webkitAudioContext)();var o=ctx.createOscillator();var g=ctx.createGain();o.connect(g);g.connect(ctx.destination);o.type='sawtooth';o.frequency.setValueAtTime(400,ctx.currentTime);o.frequency.linearRampToValueAtTime(1200,ctx.currentTime+0.5);o.frequency.linearRampToValueAtTime(400,ctx.currentTime+1.0);o.frequency.linearRampToValueAtTime(1200,ctx.currentTime+1.5);g.gain.setValueAtTime(0.2,ctx.currentTime);o.start();o.stop(ctx.currentTime+1.6);</script>"
    elif choice == "BELL (Mandir jaisa)":
        js = "<script>var ctx=new (window.AudioContext||window.webkitAudioContext)();function bell(f,s){var o=ctx.createOscillator();var g=ctx.createGain();o.connect(g);g.connect(ctx.destination);o.frequency.value=f;o.type='sine';g.gain.setValueAtTime(0.4,ctx.currentTime+s);g.gain.exponentialRampToValueAtTime(0.01,ctx.currentTime+s+1.0);o.start(ctx.currentTime+s);o.stop(ctx.currentTime+s+1.0);}bell(1046,0);bell(1568,0.1);bell(2093,0.2);</script>"
    elif choice == "BEEP-BEEP (Fast)":
        js = "<script>var ctx=new (window.AudioContext||window.webkitAudioContext)();function beep(s){var o=ctx.createOscillator();var g=ctx.createGain();o.connect(g);g.connect(ctx.destination);o.frequency.value=1000;g.gain.setValueAtTime(0.3,ctx.currentTime+s);g.gain.exponentialRampToValueAtTime(0.01,ctx.currentTime+s+0.15);o.start(ctx.currentTime+s);o.stop(ctx.currentTime+s+0.15);}beep(0);beep(0.2);beep(0.4);beep(0.6);beep(0.8);</script>"
    if js: components.html(js, height=0)

if st.sidebar.button("SOUND TEST KARO", use_container_width=True):
    play_alert_sound(SOUND_CHOICE)
    st.sidebar.success("Baji?")

if not UPSTOX_TOKEN:
    st.warning("Pehle Left Side me Upstox Token dalo!")
    st.stop()

PRO_LIST = ["RELIANCE.NS","TCS.NS","HDFCBANK.NS","INFY.NS","ICICIBANK.NS","SBIN.NS","BHARTIARTL.NS","ITC.NS","LT.NS","HINDUNILVR.NS","AXISBANK.NS","KOTAKBANK.NS","BAJFINANCE.NS","ASIANPAINT.NS","MARUTI.NS","TITAN.NS","SUNPHARMA.NS","TATAMOTORS.NS","TATASTEEL.NS","JSWSTEEL.NS","HINDALCO.NS","COALINDIA.NS","NTPC.NS","POWERGRID.NS","ONGC.NS","BPCL.NS","IOC.NS","ADANIENT.NS","ADANIPORTS.NS","ULTRACEMCO.NS","GRASIM.NS","HDFCLIFE.NS","SBILIFE.NS","BAJAJFINSV.NS","BAJAJ-AUTO.NS","EICHERMOT.NS","HEROMOTOCO.NS","M&M.NS","TVSMOTOR.NS","ASHOKLEY.NS","DRREDDY.NS","CIPLA.NS","DIVISLAB.NS","APOLLOHOSP.NS","LUPIN.NS","ZYDUSLIFE.NS","TORNTPHARM.NS","AUROPHARMA.NS","ALKEM.NS","IPCALAB.NS","WIPRO.NS","HCLTECH.NS","TECHM.NS","LTIM.NS","PERSISTENT.NS","COFORGE.NS","MPHASIS.NS","TATACONSUM.NS","NESTLEIND.NS","BRITANNIA.NS","DABUR.NS","GODREJCP.NS","MARICO.NS","COLPAL.NS","UBL.NS","PIDILITIND.NS","BERGEPAINT.NS","HAVELLS.NS","VOLTAS.NS","DIXON.NS","AMBUJACEM.NS","SHREECEM.NS","ACC.NS","DLF.NS","GODREJPROP.NS","OBEROIRLTY.NS","PRESTIGE.NS","PHOENIXLTD.NS","INDUSINDBK.NS","FEDERALBNK.NS","PNB.NS","BANKBARODA.NS","CANBK.NS","UNIONBANK.NS","IDFCFIRSTB.NS","AUBANK.NS","SHRIRAMFIN.NS","CHOLAFIN.NS","MUTHOOTFIN.NS","PFC.NS","RECLTD.NS","IRFC.NS","HAL.NS","BEL.NS","BDL.NS","MAZAGON.NS","COCHINSHIP.NS","RVNL.NS","IRCON.NS","NBCC.NS","NHPC.NS","SJVN.NS","TATAPOWER.NS","ADANIGREEN.NS","ADANIENSOL.NS","TORNTPOWER.NS","JSWENERGY.NS","GAIL.NS","PETRONET.NS","IGL.NS","JINDALSTEL.NS","SAIL.NS","NMDC.NS","VEDL.NS","HINDCOPPER.NS","NATIONALUM.NS","TATAELXSI.NS","KPITTECH.NS","TATACOMM.NS","JIOFIN.NS","ZOMATO.NS","PAYTM.NS","NYKAA.NS","DMART.NS","TRENT.NS","VBL.NS","JUBLFOOD.NS","DEVYANI.NS","TITAGARH.NS","CGPOWER.NS","SUZLON.NS","INOXWIND.NS","TATATECH.NS","IDEA.NS","CONCOR.NS","IRCTC.NS","BEML.NS","KPIL.NS","KALYANKJIL.NS"]

SECTOR_MAP = {"HDFCBANK":"BANK","ICICIBANK":"BANK","AXISBANK":"BANK","KOTAKBANK":"BANK","SBIN":"BANK","PNB":"BANK","BANKBARODA":"BANK","CANBK":"BANK","UNIONBANK":"BANK","INDUSINDBK":"BANK","FEDERALBNK":"BANK","IDFCFIRSTB":"BANK","AUBANK":"BANK","BAJFINANCE":"FINANCE","BAJAJFINSV":"FINANCE","CHOLAFIN":"FINANCE","SHRIRAMFIN":"FINANCE","MUTHOOTFIN":"FINANCE","PFC":"FINANCE","RECLTD":"FINANCE","JIOFIN":"FINANCE","MARUTI":"AUTO","TATAMOTORS":"AUTO","M&M":"AUTO","BAJAJ-AUTO":"AUTO","EICHERMOT":"AUTO","HEROMOTOCO":"AUTO","TVSMOTOR":"AUTO","ASHOKLEY":"AUTO","TCS":"IT","INFY":"IT","HCLTECH":"IT","WIPRO":"IT","TECHM":"IT","LTIM":"IT","PERSISTENT":"IT","COFORGE":"IT","MPHASIS":"IT","TATAELXSI":"IT","KPITTECH":"IT","SUNPHARMA":"PHARMA","CIPLA":"PHARMA","DRREDDY":"PHARMA","DIVISLAB":"PHARMA","LUPIN":"PHARMA","AUROPHARMA":"PHARMA","ZYDUSLIFE":"PHARMA","ALKEM":"PHARMA","TORNTPHARM":"PHARMA","IPCALAB":"PHARMA","RELIANCE":"ENERGY","NTPC":"ENERGY","ONGC":"ENERGY","POWERGRID":"ENERGY","BPCL":"ENERGY","IOC":"ENERGY","GAIL":"ENERGY","TATAPOWER":"ENERGY","ADANIGREEN":"ENERGY","JSWENERGY":"ENERGY","TATASTEEL":"METAL","JSWSTEEL":"METAL","HINDALCO":"METAL","VEDL":"METAL","SAIL":"METAL","JINDALSTEL":"METAL","NMDC":"METAL","HAL":"DEFENCE","BEL":"DEFENCE","BDL":"DEFENCE","MAZAGON":"DEFENCE","COCHINSHIP":"DEFENCE","TITAN":"FMCG","HINDUNILVR":"FMCG","ITC":"FMCG","NESTLEIND":"FMCG","BRITANNIA":"FMCG","DABUR":"FMCG","TATACONSUM":"FMCG","DMART":"FMCG","TRENT":"FMCG","VBL":"FMCG","DLF":"REALTY","GODREJPROP":"REALTY","OBEROIRLTY":"REALTY","PRESTIGE":"REALTY","HDFCLIFE":"INSURANCE","SBILIFE":"INSURANCE"}

REPO_STOCKS = ["HDFCBANK","ICICIBANK","AXISBANK","KOTAKBANK","SBIN","PNB","BANKBARODA","CANBK","BAJFINANCE","BAJAJFINSV","CHOLAFIN","SHRIRAMFIN","PFC","RECLTD","DLF","GODREJPROP","OBEROIRLTY","MARUTI","TATAMOTORS","M&M","HEROMOTOCO"]
BANK_METER_STOCKS = ["HDFCBANK","ICICIBANK","AXISBANK","KOTAKBANK","SBIN"]

def send_telegram(msg):
    if not ENABLE_TELEGRAM or not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID: return
    try:
        url = "https://api.telegram.org/bot" + TELEGRAM_TOKEN + "/sendMessage"
        requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": msg}, timeout=10)
    except: pass

_ema_cache = {}
def get_ema_data(access_token, instrument_key):
    now_ts = time.time()
    if instrument_key in _ema_cache:
        ct, cd = _ema_cache[instrument_key]
        if now_ts - ct < 60: return cd
    encoded_key = quote(instrument_key, safe="")
    url = "https://api.upstox.com/v2/historical-candle/intraday/" + encoded_key + "/" + INTERVAL
    headers = {"Accept": "application/json", "Authorization": "Bearer " + access_token}
    try:
        resp = requests.get(url, headers=headers, timeout=10)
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
        result = {"EMA9": round(float(last["ema9"]),2), "EMA21": round(float(last["ema21"]), 2), "EMA26": round(float(last["ema26"]),2), "AvgCandleVol": round(float(avg_vol),0), "LastCandleVol": int(last["volume"])}
        _ema_cache[instrument_key] = (now_ts, result)
        return result
    except: return None
    @st.cache_data(ttl=3600)
    def get_all_instruments():
    try:
        url = "https://assets.upstox.com/market-quote/instruments/exchange/NSE.json.gz"
        r = requests.get(url, timeout=30)
        data = gzip.decompress(r.content).decode()
        j = json.loads(data)
        m = {}
        for x in j:
            ex = str(x.get("exchange","")).upper()
            seg = str(x.get("segment","")).upper()
            itype = str(x.get("instrument_type","")).upper()
            sym = x.get("tradingsymbol")
            if not sym: continue
            if ex == "NSE" and (seg == "NSE_EQ" or itype == "EQ" or seg == ""):
                m[sym] = x["instrument_key"]
        if len(m) == 0:
            for x in j:
                if x.get("tradingsymbol") and x.get("instrument_key"):
                    m[x["tradingsymbol"]] = x["instrument_key"]
        return m
    except Exception as e:
        return {"__ERROR__": str(e)}

ALL_MAP = get_all_instruments()

if CHECK_MODE:
    if "__ERROR__" in ALL_MAP:
        st.error("❌ CHECK 1 FAIL: Instrument List nahi aayi - Error: " + ALL_MAP["__ERROR__"])
        st.stop()
    else:
        st.success(f"✅ CHECK 1 PASS: Instrument List aa gayi - Total {len(ALL_MAP)} stocks")

def get_full_scan(access_token, stock_names):
    url = "https://api.upstox.com/v2/market-quote/quotes"
    headers = {"Accept": "application/json", "Authorization": "Bearer " + access_token}
    results = []
    keys_list = [ALL_MAP[s] for s in stock_names if s in ALL_MAP]
    rev = {v:k for k,v in ALL_MAP.items() if k != "__ERROR__"}
    if CHECK_MODE:
        st.info(f"🔍 CHECK 2: Teri List me {len(stock_names)} stocks | Map me mile {len(keys_list)} | Missing {len(stock_names)-len(keys_list)}")
        missing = [s for s in stock_names if s not in ALL_MAP]
        if missing:
            st.warning(f"⚠️ Missing stocks (Naam galat hai): {missing[:10]}")
        if len(keys_list)==0:
            st.error("❌ CHECK 2 FAIL: Koi bhi key nahi mili - ALL_MAP khali hai!")
            return pd.DataFrame()
    progress = st.progress(0)
    total = len(keys_list)
    done = 0
    for i in range(0, len(keys_list), 100):
        batch_keys = ",".join(keys_list[i:i+100])
        data = None
        last_status = 0
        last_err = ""
        for attempt in range(3):
            try:
                response = requests.get(url, headers=headers, params={"instrument_key": batch_keys}, timeout=15)
                last_status = response.status_code
                if response.status_code == 401:
                    st.error("❌ CHECK 3 FAIL: Token expire! Naya token dalo. Status 401")
                    return pd.DataFrame()
                if response.status_code == 429:
                    if CHECK_MODE: st.warning("⚠️ Rate Limit 429 - 5 sec ruk raha hu...")
                    time.sleep(5); continue
                if response.status_code != 200:
                    last_err = response.text[:300]
                    break
                data = response.json().get("data", {})
                break
            except Exception as e:
                last_err = str(e)
                time.sleep(2)
        if CHECK_MODE and i==0:
            if data:
                st.success(f"✅ CHECK 3 PASS: Upstox se data aa gaya! Pehle batch me {len(data)} stocks mile. Status {last_status}")
            else:
                st.error(f"❌ CHECK 3 FAIL: Upstox se data nahi aaya! Status {last_status} | Error: {last_err}")
                st.stop()
        if not data: continue
        for key, info in data.items():
            done += 1
            progress.progress(done/total if total>0 else 1)
            stock_name = rev.get(key, key)
            ohlc = info.get("ohlc", {})
            ltp = info.get("last_price",0) or 0
            prev_close = ohlc.get("close",0) or 0
            high = ohlc.get("high",0) or 0
            low = ohlc.get("low",0) or 0
            vwap = info.get("average_price",0) or 0
            volume = info.get("volume",0) or 0
            buy_qty = info.get("total_buy_quantity",0) or 0
            sell_qty = info.get("total_sell_quantity",0) or 0
            depth = info.get("depth", {})
            buy_depth = depth.get("buy", [])
            sell_depth = depth.get("sell", [])
            top_buy_qty = buy_depth[0].get("quantity",0) if buy_depth else 0
            top_sell_qty = sell_depth[0].get("quantity",0) if sell_depth else 0
            if prev_close<=0 or low<=0 or high<=0 or volume < MIN_VOLUME: continue
            change_pct = ((ltp-prev_close)/prev_close)*100
            range_pct = ((high-low)/low)*100
            if range_pct < MIN_RANGE_PCT: continue
            vwap_diff_pct = ((ltp-vwap)/vwap)*100 if vwap>0 else 0
            bs_ratio = round(buy_qty/sell_qty,2) if sell_qty>0 else 99.99
            total_qty = buy_qty + sell_qty
            buy_pct = round((buy_qty/total_qty)*100,1) if total_qty>0 else 0
            sell_pct = round((sell_qty/total_qty)*100,1) if total_qty>0 else 0
            dist_from_high = ((high-ltp)/high)*100
            dist_from_low = ((ltp-low)/low)*100
            results.append({"Stock": stock_name, "_key": key, "LTP": round(ltp,2), "Chg_%": round(change_pct,2), "Range_%": round(range_pct,2), "Volume": int(volume), "Buy_Qty": int(buy_qty), "Sell_Qty": int(sell_qty), "Buy_%": buy_pct, "Sell_%": sell_pct, "Buy/Sell": bs_ratio, "Top_Buy_Qty": int(top_buy_qty), "Top_Sell_Qty": int(top_sell_qty), "VWAP": round(vwap,2), "VWAP_Diff_%": round(vwap_diff_pct,2), "Above_VWAP": "✅" if ltp>vwap else "❌", "High_Se_Dur_%": round(dist_from_high,2), "Low_Se_Upar_%": round(dist_from_low,2)})
    if results:
        df_temp = pd.DataFrame(results).sort_values(by="Chg_%", ascending=False).head(20)
        top_keys = set(df_temp["_key"].tolist())
        final_results = []
        for r in results:
            ema9=ema21=ema26=0
            ema_status="OFF"
            vol_spike=0
            avg_candle_vol=0
            last_candle_vol=0
            if r["_key"] in top_keys:
                ema_data = get_ema_data(access_token, r["_key"])
                if ema_data:
                    ema9,ema21,ema26 = ema_data["EMA9"],ema_data["EMA21"],ema_data["EMA26"]
                    avg_candle_vol = ema_data["AvgCandleVol"]
                    last_candle_vol = ema_data["LastCandleVol"]
                    if ema9>ema21>ema26: ema_status="BULLISH"
                    elif ema9<ema21<ema26: ema_status="BEARISH"
                    else: ema_status="MIXED"
                    if ema_data["AvgCandleVol"]>0:
                        vol_spike = round(ema_data["LastCandleVol"]/ema_data["AvgCandleVol"],2)
            above_vwap = r["LTP"]>r["VWAP"]
            if ema_status=="BULLISH" and above_vwap and r["Chg_%"]>0:
                signal = "🟢 STRONG BUY"
            elif ema_status=="BEARISH" and not above_vwap and r["Chg_%"]<0:
                signal = "🔴 STRONG SELL"
            elif r["Chg_%"]>0:
                signal = "🟢 UP"
            else:
                signal = "🔴 DOWN"
            repo_tag = ""
            if r["Stock"] in REPO_STOCKS:
                if r["Stock"] in ["HDFCBANK","ICICIBANK","AXISBANK","KOTAKBANK","SBIN","PNB","BANKBARODA","CANBK"]:
                    repo_tag = "BANK FAYDA" if r["Chg_%"]>0 else "BANK DOWN?"
                elif r["Stock"] in ["BAJFINANCE","BAJAJFINSV","CHOLAFIN","SHRIRAMFIN","PFC","RECLTD"]:
                    repo_tag = "NBFC FAYDA"
                elif r["Stock"] in ["DLF","GODREJPROP","OBEROIRLTY"]:
                    repo_tag = "REALTY FAYDA"
                elif r["Stock"] in ["MARUTI","TATAMOTORS","M&M","HEROMOTOCO"]:
                    repo_tag = "AUTO FAYDA"
            r.update({"Sector": SECTOR_MAP.get(r["Stock"],"OTHER"), "Avg_Candle_Vol": int(avg_candle_vol), "Last_Candle_Vol": int(last_candle_vol), "Vol_Spike": vol_spike, "EMA9": ema9, "EMA21": ema21, "EMA26": ema26, "EMA_Signal": ema_status, "Signal": signal, "Repo_Tag": repo_tag})
            r.pop("_key", None)
            final_results.append(r)
        df = pd.DataFrame(final_results)
        if not df.empty:
            df = df.sort_values(by="Chg_%", ascending=False)
        return df
    return pd.DataFrame()

st.subheader("🔥 PRO TOP-5 - FULL SIGNAL ke saath - SERIAL WISE")
all_syms = [s.replace(".NS","") for s in PRO_LIST]
df_full = get_full_scan(UPSTOX_TOKEN, all_syms)

if not df_full.empty:
    st.dataframe(df_full.head(5), use_container_width=True, hide_index=True)
    top1 = df_full.iloc[0]
    if top1["Signal"] == "🟢 STRONG BUY":
        play_alert_sound(SOUND_CHOICE)
        send_telegram(f"TOPU STRONG BUY: {top1['Stock']} {top1['Chg_%']}% | EMA {top1['EMA_Signal']} | VWAP {top1['Above_VWAP']} | Vol Spike {top1['Vol_Spike']}x")
    st.markdown("---")
    st.subheader("📂 SECTOR WISE - FULL SYSTEM - Serial Wise (Tez wala upar)")
    sector_choice = st.selectbox("Sector Chuno", ["ALL (Sabhi 500)", "REPO IMPACT (Naya)", "BANK", "FINANCE", "AUTO", "IT", "PHARMA", "ENERGY", "METAL", "DEFENCE", "FMCG", "REALTY", "INSURANCE", "OTHER"])
    if sector_choice == "ALL (Sabhi 500)":
        df_show = df_full
    elif sector_choice == "REPO IMPACT (Naya)":
        df_show = df_full[df_full["Stock"].isin(REPO_STOCKS)]
    else:
        df_show = df_full[df_full["Sector"]==sector_choice]
    df_show = df_show.sort_values(by="Chg_%", ascending=False)
    if sector_choice == "BANK":
        st.markdown("### 🏦 BANK METER - Sector ke andar hi")
        bank_df = df_full[df_full["Stock"].isin(BANK_METER_STOCKS)].sort_values(by="Chg_%", ascending=False)
        if not bank_df.empty:
            avg = bank_df["Chg_%"].mean()
            c1,c2,c3 = st.columns(3)
            c1.metric("Bank Avg Chg %", f"{avg:.2f}%")
            c2.metric("Sabse Tez Bank", f"{bank_df.iloc[0]['Stock']} {bank_df.iloc[0]['Chg_%']}%")
            c3.metric("Sabse Slow Bank", f"{bank_df.iloc[-1]['Stock']} {bank_df.iloc[-1]['Chg_%']}%")
            st.dataframe(bank_df, use_container_width=True, hide_index=True)
        st.markdown("---")
    st.write(f"Total: {len(df_show)} stocks - Serial wise tez se slow tak - EMA + VWAP + Signal + Volume sab hai!")
    st.dataframe(df_show, use_container_width=True, hide_index=True)
else:
    st.warning("Data nahi aaya - Token check kar ya Market band hai! Upar CHECK dekho - kahan FAIL likha hai!")

if AUTO_REFRESH:
    time.sleep(REFRESH_SEC)
    st.rerun()
