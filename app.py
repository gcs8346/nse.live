import streamlit as st
import pandas as pd
import requests
import time
from datetime import datetime, timezone, timedelta
from urllib.parse import quote

IST = timezone(timedelta(hours=5, minutes=30))
def now_ist():
    return datetime.now(IST)

st.set_page_config(page_title="TOPU SCANNER - CLEAN", layout="wide")
st.title("TOPU SCANNER - CLEAN")
st.caption("IST: " + now_ist().strftime("%d %b %Y, %I:%M:%S %p IST"))

UPSTOX_TOKEN = st.sidebar.text_input("Upstox Token Dalo", type="password")
AUTO_REFRESH = st.sidebar.checkbox("Live ON", value=True)
REFRESH_SEC = st.sidebar.slider("Tick Speed (Sec)", 3, 15, 5)

if not UPSTOX_TOKEN:
    st.warning("Pehle Left Side me Upstox Token dalo!")
    st.stop()

# --- TUMHARA ALL_MAP / PRO_LIST YAHI RAHEGA - Maine chheda nahi ---
# ALL_MAP = { ... tumhara wala ... }
# PRO_LIST = [ ... tumhara wala ... ]
# SECTOR_MAP wala function bhi wahi rahega

# --- SIRF YE FUNCTION BADLA HAI - UPSTOX SE SEEDHA ---
def get_full_scan(token, stock_names):
    url = "https://api.upstox.com/v2/market-quote/quotes"
    headers = {"Accept": "application/json", "Authorization": "Bearer " + token}
    results = []
    seen_keys = set()
    keys_list = []
    for s in stock_names:
        if s in ALL_MAP and ALL_MAP[s] not in seen_keys:
            seen_keys.add(ALL_MAP[s])
            keys_list.append(ALL_MAP[s])
    rev = {}
    for k, v in ALL_MAP.items():
        rev[v] = k
        rev[k] = k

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
            stock = rev.get(key, key)
            if stock.startswith("NSE_EQ:"):
                stock = stock.split(":")[1]
            ohlc = info.get("ohlc", {})
            ltp = info.get("last_price", 0) or 0
            open_price = ohlc.get("open", 0) or 0
            high = ohlc.get("high", 0) or 0
            low = ohlc.get("low", 0) or 0
            # UPSTOX KA APNA PREV CLOSE - ohlc.close hi kal ka close hai
            prev = ohlc.get("close", 0) or 0
            if prev <= 0:
                prev = open_price
            if ltp <= 0 or prev <= 0:
                continue
            # CHG - UPSTOX KE PREV CLOSE SE - KHUD CALCULATE NAHI, UPSTOX KA PREV USE KIYA
            chg = ((ltp - prev) / prev) * 100
            rng = ((high - low) / low) * 100 if low > 0 else 0
            vwap = info.get("average_price", 0) or 0
            vol = info.get("volume", 0) or 0
            results.append({
                "Stock": stock,
                "Sector": SECTOR_MAP.get(stock, "OTHER"),
                "LTP": round(ltp, 2),
                "Prev_Close": round(prev, 2),
                "Chg_%": round(chg, 2),
                "Range_%": round(rng, 2),
                "Volume": int(vol),
                "VWAP": round(vwap, 2),
            })
    if not results:
        return pd.DataFrame()
    df = pd.DataFrame(results).drop_duplicates(subset=["Stock"], keep="first")
    df = df.sort_values(by="Chg_%", ascending=False)
    return df

# --- DASHBOARD - SIRF 3 CHEEZ ---
df_full = get_full_scan(UPSTOX_TOKEN, PRO_LIST)
sector_choice = st.selectbox("👉 Sector Chun:", ["ALL","BANK","FINANCE","AUTO","IT","PHARMA","ENERGY","METAL","DEFENCE","FMCG","REALTY","INSURANCE","CEMENT","OTHER"])

if df_full.empty:
    st.warning("Data nahi aaya - Token check kar ya Market band hai!")
    st.stop()

if sector_choice == "ALL":
    df_show = df_full
else:
    df_show = df_full[df_full["Sector"] == sector_choice]

df_sorted = df_show.sort_values(by="Chg_%", ascending=False).reset_index(drop=True)
top_up = df_sorted[df_sorted["Chg_%"] > 0].head(5)
top_down = df_sorted[df_sorted["Chg_%"] < 0].sort_values(by="Chg_%", ascending=True).head(5)

# --- EK HI COPY - POORA DASHBOARD ---
import streamlit.components.v1 as components
full_txt = "TOP 5 UP\n" + top_up.to_csv(index=False, sep="\t") + "\nTOP 5 DOWN\n" + top_down.to_csv(index=False, sep="\t") + "\nPOORI LIST\n" + df_show.to_csv(index=False, sep="\t")
safe_txt = full_txt.replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")
components.html(f"""
<button onclick="navigator.clipboard.writeText(`{safe_txt}`).then(()=>{{document.getElementById('ok1').innerText='✅ POORA DASHBOARD COPY HO GAYA!'}})" style="background:#25D366;color:white;padding:14px 20px;border:none;border-radius:10px;font-size:17px;width:100%;">📋 EK CLICK ME POORA DASHBOARD COPY KARO</button>
<p id="ok1" style="text-align:center;"></p>
""", height=70)

st.subheader("🟢 TOP 5 UP WALE")
st.dataframe(top_up, use_container_width=True, hide_index=True)

st.subheader("🔴 TOP 5 DOWN WALE")
st.dataframe(top_down, use_container_width=True, hide_index=True)

st.subheader(f"📋 POORI LIST - {sector_choice} - Total: {len(df_show)}")
st.dataframe(df_show, use_container_width=True, hide_index=True)

if AUTO_REFRESH:
    time.sleep(REFRESH_SEC)
    st.rerun()
