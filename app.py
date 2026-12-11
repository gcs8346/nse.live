import streamlit as st
import pandas as pd
import requests
import time
import gzip, json, io, csv, zipfile
from datetime import datetime, timezone, timedelta
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
IST = timezone(timedelta(hours=5, minutes=30))
def now_ist():
    return datetime.now(IST)
st.set_page_config(page_title="TOPU SCANNER V6 - PREV ONCE + FAST", layout="wide")
st.title("TOPU SCANNER V6 - PREV ONCE + FAST")
st.caption("500 Stocks | Prev Close Ek Baar + Fast Scan | IST: " + now_ist().strftime("%d %b %Y, %I:%M:%S %p IST"))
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
if now_ist().hour >= 16 or now_ist().hour < 9:
    MIN_VOLUME = 0
    MIN_RANGE_PCT = 0.0
st.sidebar.success("IST: " + now_ist().strftime("%I:%M:%S %p") + " | Repo: 6.0%")
if not UPSTOX_TOKEN:
    st.warning("Pehle Left Side me Upstox Token dalo!")
    st.stop()
# ALL_MAP, PRO_LIST, SECTOR_MAP, REPO_STOCKS - purana wala yahin rakho
if "PREV_DICT" not in st.session_state:
    st.session_state.PREV_DICT = {}
    st.session_state.PREV_DATE = ""
def get_prev_close_once(token, key, stock):
    today_str = now_ist().strftime("%Y-%m-%d")
    if st.session_state.PREV_DATE != today_str:
        st.session_state.PREV_DICT = {}
        st.session_state.PREV_DATE = today_str
    if stock in st.session_state.PREV_DICT:
        return st.session_state.PREV_DICT[stock]
    to_date = now_ist().strftime("%Y-%m-%d")
    from_date = (now_ist() - timedelta(days=10)).strftime("%Y-%m-%d")
    enc = quote(key, safe="")
    url = "https://api.upstox.com/v2/historical-candle/" + enc + "/day/1/" + to_date + "/" + from_date
    headers = {"Accept": "application/json", "Authorization": "Bearer " + token}
    try:
        resp = requests.get(url, headers=headers, timeout=8)
        if resp.status_code == 200:
            candles = resp.json().get("data", {}).get("candles", [])
            if len(candles) >= 2:
                candles_sorted = sorted(candles, key=lambda x: x[0])
                prev_close = float(candles_sorted[-2][4])
                st.session_state.PREV_DICT[stock] = prev_close
                return prev_close
    except:
        pass
    return 0
# NSE CSV + Upstox Loader - purana wala yahin rakho
def send_telegram(msg):
    if not ENABLE_TELEGRAM or not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        return
    try:
        url = "https://api.telegram.org/bot" + TELEGRAM_TOKEN + "/sendMessage"
        requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": msg}, timeout=10)
    except:
        pass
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
    def _fetch_prev(stk):
        try:
            return stk, get_prev_close_once(token, ALL_MAP.get(stk, ""), stk)
        except:
            return stk, 0
    try:
        with ThreadPoolExecutor(max_workers=20) as ex:
            for _stk, _pv in ex.map(_fetch_prev, stock_names):
                if _pv > 0:
                    st.session_state.PREV_DICT[_stk] = _pv
    except:
        pass
    for i in range(0, len(stock_names), 100):
        batch = stock_names[i:i+100]
        seen_keys = set()
        keys_list = []
        for stock in batch:
            if stock in ALL_MAP and ALL_MAP[stock] not in seen_keys:
                seen_keys.add(ALL_MAP[stock])
                keys_list.append(ALL_MAP[stock])
        rev = {}
        for k, v in ALL_MAP.items():
            rev[v] = k
            if "|" in v:
                rev[v.replace("|", ":")] = k
            rev[f"NSE_EQ:{k}"] = k
            rev[f"BSE_EQ:{k}"] = k
            rev[k] = k
        progress = st.progress(0)
        total = len(keys_list)
        done = 0
        for j in range(0, len(keys_list), 100):
            batch_q = ",".join(keys_list[j:j+100])
            data = None
            for attempt in range(3):
                try:
                    resp = requests.get(url, headers=headers, params={"instrument_key": batch_q}, timeout=15)
                    if resp.status_code == 401:
                        st.error("❌ Token expire! Naya token dalo.")
                        break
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
                if stock.startswith("NSE_EQ:") or stock.startswith("BSE_EQ:"):
                    stock = stock.split(":")[1]
                ohlc = info.get("ohlc", {})
                ltp = info.get("last_price", 0) or 0
                prev_from_api = 0
                if isinstance(ohlc, dict):
                    prev_from_api = ohlc.get("close", 0) or 0
                    high = ohlc.get("high", 0) or 0
                    low = ohlc.get("low", 0) or 0
                else:
                    high = 0
                    low = 0
                vwap = info.get("average_price", 0) or 0
                vol = info.get("volume", 0) or 0
                buy_q = info.get("total_buy_quantity", 0) or 0
                sell_q = info.get("total_sell_quantity", 0) or 0
                if low <= 0 or high <= 0 or vol < MIN_VOLUME:
                    continue
                rng_temp = ((high - low) / low) * 100
                if rng_temp < MIN_RANGE_PCT:
                    continue
                open_price = ohlc.get("open", 0) or 0
                prev = st.session_state.PREV_DICT.get(stock, 0) or 0
                if prev <= 0 or prev == ltp:
                    prev = prev_from_api if prev_from_api > 0 and prev_from_api != ltp else open_price
                if prev <= 0:
                    prev = ltp
                chg = ((ltp - prev) / prev) * 100 if prev > 0 else 0
                rng = rng_temp
                vwap_diff = ((ltp - vwap) / vwap) * 100 if vwap > 0 else 0
                bs = round(buy_q / sell_q, 2) if sell_q > 0 else 99.99
                tot = buy_q + sell_q
                buy_pct = round((buy_q / tot) * 100, 1) if tot > 0 else 0
                sell_pct = round((sell_q / tot) * 100, 1) if tot > 0 else 0
                results.append({"Stock": stock, "_key": key, "LTP": round(ltp, 2), "Prev_Close": round(prev, 2), "Chg_%": round(chg, 2), "Range_%": round(rng, 2), "Volume": int(vol), "Buy_Qty": int(buy_q), "Sell_Qty": int(sell_q), "Buy_%": buy_pct, "Sell_%": sell_pct, "Buy/Sell": bs, "VWAP": round(vwap, 2), "VWAP_Diff_%": round(vwap_diff, 2), "Above_VWAP": "✅" if ltp > vwap else "❌", "High_Se_Dur_%": round(((high - ltp) / high) * 100, 2), "Low_Se_Upar_%": round(((ltp - low) / low) * 100, 2)})
    if not results:
        return pd.DataFrame()
    df_temp = pd.DataFrame(results).sort_values(by="Range_%", ascending=False).head(20)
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
        df = df.drop_duplicates(subset=["Stock"], keep="first")
        df = df.sort_values(by="Range_%", ascending=False)
    return df

def show_copy_block(df_to_copy, title="COPY TABLE"):
    if df_to_copy is None or df_to_copy.empty:
        return
    st.markdown(f"### 📋 {title} - COPY KARNE KE LIYE")
    csv_data = df_to_copy.to_csv(index=False).encode("utf-8")
    st.download_button(f"⬇️ {title} - CSV Download Karo", data=csv_data, file_name=f"{title.replace(' ','_')}.csv", mime="text/csv", key=f"dl_{title}_{len(df_to_copy)}")
    txt = df_to_copy.to_csv(index=False, sep="\t")
    st.text_area(f"{title} - Isko Select All -> Copy Karo, Mujhe Bhej Do", value=txt, height=180, key=f"txt_{title}_{len(df_to_copy)}")
    import streamlit.components.v1 as components
    safe_txt = txt.replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")
    components.html(f"""
    <button onclick="navigator.clipboard.writeText(`{safe_txt}`).then(()=>{{document.getElementById('ok_{title}').innerText='✅ COPY HO GAYA!'}})" style="background:#25D366;color:white;padding:12px 20px;border:none;border-radius:10px;font-size:16px;width:100%;">📋 EK CLICK ME POORA TABLE COPY KARO</button>
    <p id="ok_{title}" style="text-align:center;"></p>
    """, height=70)
st.subheader("🔥 PRO TOP-5 - FULL SIGNAL ke saath")
df_full = get_full_scan(UPSTOX_TOKEN, PRO_LIST)
sector_choice = st.selectbox("👉 Sector Chun:", ["ALL","BANK","FINANCE","AUTO","IT","PHARMA","ENERGY","METAL","DEFENCE","FMCG","REALTY","INSURANCE","CEMENT","OTHER","REPO IMPACT"])
if df_full.empty:
    st.warning("Data nahi aaya - Token check kar ya Market band hai!")
    st.stop()
st.info(f"✅ Prev Close Check - WIPRO ka Prev: {df_full[df_full['Stock']=='WIPRO']['Prev_Close'].values[0] if 'WIPRO' in df_full['Stock'].values else 'N/A'} | Chg_% 0 wale: {(df_full['Chg_%']==0).sum()} stocks")
if sector_choice == "ALL":
    df_show = df_full
elif sector_choice == "REPO IMPACT":
    df_show = df_full[df_full["Stock"].isin(REPO_STOCKS)]
else:
    df_show = df_full[df_full["Sector"] == sector_choice]
if not df_show.empty:
    top1 = df_show.iloc[0]
    if top1["Signal"] == "🟢 STRONG BUY":
        send_telegram(f"TOPU STRONG BUY: {top1['Stock']} {top1['Chg_%']}% | Sector {top1['Sector']} | EMA {top1['EMA_Signal']} | VWAP {top1['Above_VWAP']} | Vol Spike {top1['Vol_Spike']}x")
st.markdown("---")
st.subheader(f"🔥 TOP-10 - {sector_choice} - 5 UP + 5 DOWN")
if not df_show.empty:
    df_sorted = df_show.sort_values(by="Range_%", ascending=False).reset_index(drop=True)
    df_up_only = df_sorted[df_sorted["Chg_%"] > 0].sort_values(by="Chg_%", ascending=False)
    df_down_only = df_sorted[df_sorted["Chg_%"] < 0].sort_values(by="Chg_%", ascending=True)
    top_up = df_up_only.head(5)
    top_down = df_down_only.head(5)
    import streamlit.components.v1 as components
    _master_txt = "TOP 5 UP\n" + top_up[["Stock","Sector","LTP","Prev_Close","Chg_%","Volume","Signal"]].to_csv(index=False, sep="\t") + "\nTOP 5 DOWN\n" + top_down[["Stock","Sector","LTP","Prev_Close","Chg_%","Volume","Signal"]].to_csv(index=False, sep="\t") + "\nPOORI LIST\n" + df_show.to_csv(index=False, sep="\t")
    _safe_master = _master_txt.replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")
    components.html(f"""
    <button onclick="navigator.clipboard.writeText(`{_safe_master}`).then(()=>{{document.getElementById('ok_master').innerText='✅ POORA DASHBOARD COPY HO GAYA!'}})" style="background:#25D366;color:white;padding:14px 20px;border:none;border-radius:10px;font-size:17px;width:100%;">📋 EK CLICK ME POORA DASHBOARD COPY KARO - 5 UP + 5 DOWN + POORI LIST</button>
    <p id="ok_master" style="text-align:center;"></p>
    """, height=70)
    st.write("🟢 TOP 5 UP WALE - POSITIVE (Chg_% > 0 wale hi)")
    if not top_up.empty:
        st.dataframe(top_up[["Stock","Sector","LTP","Prev_Close","Chg_%","Volume","Signal"]], use_container_width=True, hide_index=True)
        show_copy_block(top_up[["Stock","Sector","LTP","Prev_Close","Chg_%","Volume","Signal"]], title="TOP 5 UP")
    else:
        st.write("Is Sector me UP wala koi stock nahi hai")
    st.write("🔴 TOP 5 DOWN WALE - NEGATIVE (Chg_% < 0 wale hi)")
    if not top_down.empty:
        st.dataframe(top_down[["Stock","Sector","LTP","Prev_Close","Chg_%","Volume","Signal"]], use_container_width=True, hide_index=True)
        show_copy_block(top_down[["Stock","Sector","LTP","Prev_Close","Chg_%","Volume","Signal"]], title="TOP 5 DOWN")
    else:
        st.write("Is Sector me DOWN wala koi alag stock nahi hai - sab UP me hain")
    df_show = df_show.sort_values("Range_%", ascending=False)
    st.write("📋 POORI LIST - Is Sector Ki")
    st.write(f"Total: {len(df_show)} stocks")
    st.dataframe(df_show, use_container_width=True, hide_index=True)
    show_copy_block(df_show, title="POORI LIST")
else:
    st.write("Is Sector me abhi koi Stock Filter me pass nahi hua")
if AUTO_REFRESH:
    time.sleep(REFRESH_SEC)
    st.rerun()
