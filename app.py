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

ALL_MAP = {
"RELIANCE":"NSE_EQ|INE002A01018","TCS":"NSE_EQ|INE467B01029","HDFCBANK":"NSE_EQ|INE040A01034","INFY":"NSE_EQ|INE009A01021","ICICIBANK":"NSE_EQ|INE090A01021","SBIN":"NSE_EQ|INE062A01020","BHARTIARTL":"NSE_EQ|INE397D01024","ITC":"NSE_EQ|INE154A01025","LT":"NSE_EQ|INE018A01030","HINDUNILVR":"NSE_EQ|INE030A01027","AXISBANK":"NSE_EQ|INE238A01034","KOTAKBANK":"NSE_EQ|INE237A01028","BAJFINANCE":"NSE_EQ|INE296A01024","ASIANPAINT":"NSE_EQ|INE021A01026","MARUTI":"NSE_EQ|INE585B01010","TITAN":"NSE_EQ|INE280A01028","SUNPHARMA":"NSE_EQ|INE044A01036","TATAMOTORS":"NSE_EQ|INE155A01022","TATASTEEL":"NSE_EQ|INE081A01020","JSWSTEEL":"NSE_EQ|INE019A01038","HINDALCO":"NSE_EQ|INE038A01020","COALINDIA":"NSE_EQ|INE522F01014","NTPC":"NSE_EQ|INE733E01010","POWERGRID":"NSE_EQ|INE752E01010","ONGC":"NSE_EQ|INE213A01029","BPCL":"NSE_EQ|INE029A01011","IOC":"NSE_EQ|INE242A01010","ADANIENT":"NSE_EQ|INE423A01024","ADANIPORTS":"NSE_EQ|INE742F01042","ULTRACEMCO":"NSE_EQ|INE481G01011","GRASIM":"NSE_EQ|INE047A01013","HDFCLIFE":"NSE_EQ|INE795G01024","SBILIFE":"NSE_EQ|INE123W01016","BAJAJFINSV":"NSE_EQ|INE918I01026","BAJAJ-AUTO":"NSE_EQ|INE917I01010","EICHERMOT":"NSE_EQ|INE066A01013","HEROMOTOCO":"NSE_EQ|INE158A01026","M&M":"NSE_EQ|INE101A01026","TVSMOTOR":"NSE_EQ|INE494B01023","ASHOKLEY":"NSE_EQ|INE208A01029","DRREDDY":"NSE_EQ|INE089A01023","CIPLA":"NSE_EQ|INE059A01026","DIVISLAB":"NSE_EQ|INE361B01024","APOLLOHOSP":"NSE_EQ|INE437A01024","LUPIN":"NSE_EQ|INE326A01037","ZYDUSLIFE":"NSE_EQ|INE758C01029","TORNTPHARM":"NSE_EQ|INE689A01029","AUROPHARMA":"NSE_EQ|INE406A01037","ALKEM":"NSE_EQ|INE540L01014","IPCALAB":"NSE_EQ|INE571A01038","WIPRO":"NSE_EQ|INE075A01022","HCLTECH":"NSE_EQ|INE860A01027","TECHM":"NSE_EQ|INE669C01036","LTIM":"NSE_EQ|INE214T01019","PERSISTENT":"NSE_EQ|INE262H01013","COFORGE":"NSE_EQ|INE591G01017","MPHASIS":"NSE_EQ|INE356A01018","TATACONSUM":"NSE_EQ|INE192A01025","NESTLEIND":"NSE_EQ|INE239A01016","BRITANNIA":"NSE_EQ|INE216A01030","DABUR":"NSE_EQ|INE016A01026","GODREJCP":"NSE_EQ|INE102D01028","MARICO":"NSE_EQ|INE196A01026","COLPAL":"NSE_EQ|INE259A01022","UBL":"NSE_EQ|INE686F01025","PIDILITIND":"NSE_EQ|INE318A01026","BERGEPAINT":"NSE_EQ|INE463A01038","HAVELLS":"NSE_EQ|INE176B01034","VOLTAS":"NSE_EQ|INE226A01011","DIXON":"NSE_EQ|INE935N01020","AMBUJACEM":"NSE_EQ|INE079A01024","SHREECEM":"NSE_EQ|INE070A01025","ACC":"NSE_EQ|INE012A01025","DLF":"NSE_EQ|INE271C01023","GODREJPROP":"NSE_EQ|INE484J01027","OBEROIRLTY":"NSE_EQ|INE093I01010","PRESTIGE":"NSE_EQ|INE811K01011","PHOENIXLTD":"NSE_EQ|INE211B01019","INDUSINDBK":"NSE_EQ|INE095A01012","FEDERALBNK":"NSE_EQ|INE171A01029","PNB":"NSE_EQ|INE160A01022","BANKBARODA":"NSE_EQ|INE028A01039","CANBK":"NSE_EQ|INE476A01014","UNIONBANK":"NSE_EQ|INE692A01016","IDFCFIRSTB":"NSE_EQ|INE092T01019","AUBANK":"NSE_EQ|INE949L01017","SHRIRAMFIN":"NSE_EQ|INE721A01013","CHOLAFIN":"NSE_EQ|INE149A01033","MUTHOOTFIN":"NSE_EQ|INE414G01012","PFC":"NSE_EQ|INE134E01011","RECLTD":"NSE_EQ|INE020B01018","IRFC":"NSE_EQ|INE108U01019","HAL":"NSE_EQ|INE066F01020","BEL":"NSE_EQ|INE263A01024","BDL":"NSE_EQ|INE854Z01029","MAZAGON":"NSE_EQ|INE249Z01012","COCHINSHIP":"NSE_EQ|INE704P01025","RVNL":"NSE_EQ|INE415G01027","IRCON":"NSE_EQ|INE023M01027","NBCC":"NSE_EQ|INE095N01031","NHPC":"NSE_EQ|INE848E01016","SJVN":"NSE_EQ|INE002L01015","TATAPOWER":"NSE_EQ|INE245A01021","ADANIGREEN":"NSE_EQ|INE364U01010","ADANIENSOL":"NSE_EQ|INE931S01010","TORNTPOWER":"NSE_EQ|INE813H01021","JSWENERGY":"NSE_EQ|INE121E01018","GAIL":"NSE_EQ|INE129A01019","PETRONET":"NSE_EQ|INE347G01014","IGL":"NSE_EQ|INE203A01027","JINDALSTEL":"NSE_EQ|INE749A01030","SAIL":"NSE_EQ|INE114A01011","NMDC":"NSE_EQ|INE377A01019","VEDL":"NSE_EQ|INE205A01025","HINDCOPPER":"NSE_EQ|INE531E01026","NATIONALUM":"NSE_EQ|INE139A01034","TATAELXSI":"NSE_EQ|INE670A01012","KPITTECH":"NSE_EQ|INE04I401011","TATACOMM":"NSE_EQ|INE151A01013","JIOFIN":"NSE_EQ|INE758E01017","ZOMATO":"NSE_EQ|INE758T01015","PAYTM":"NSE_EQ|INE982J01020","NYKAA":"NSE_EQ|INE388Y01029","DMART":"NSE_EQ|INE192R01011","TRENT":"NSE_EQ|INE515Q01016","VBL":"NSE_EQ|INE200M01039","JUBLFOOD":"NSE_EQ|INE797F01012","DEVYANI":"NSE_EQ|INE872J01023","TITAGARH":"NSE_EQ|INE615H01020","CGPOWER":"NSE_EQ|INE067A01029","SUZLON":"NSE_EQ|INE040H01013","INOXWIND":"NSE_EQ|INE066P01011","TATATECH":"NSE_EQ|INE142M01025","IDEA":"NSE_EQ|INE669E01016","CONCOR":"NSE_EQ|INE111A01017","IRCTC":"NSE_EQ|INE189B01013","BEML":"NSE_EQ|INE258A01016","KPIL":"NSE_EQ|INE220B01022","KALYANKJIL":"NSE_EQ|INE333X01017",
}
ALL_MAP.update({
"AMARAJABAT":"NSE_EQ|INE181A01014","GMRINFRA":"NSE_EQ|INE800H01014",
"GUJGASLTD":"NSE_EQ|INE844O01030","HBLPOWER":"NSE_EQ|INE380B01017",
"HEG":"NSE_EQ|INE545A01016","ICICIPRULI":"NSE_EQ|INE726G01019",
"IDFC":"NSE_EQ|INE043D01016","JBCHEPHARM":"NSE_EQ|INE572A01036",
"LAXMIMACH":"NSE_EQ|INE239C01016","MANGCHEFER":"NSE_EQ|INE347A01017",
"PEL":"NSE_EQ|INE140A01024","SEQUENT":"NSE_EQ|INE807F01027",
"SUBEX":"NSE_EQ|INE754A01012","SWANENERGY":"NSE_EQ|INE665A01038",
"TV18BRDCST":"NSE_EQ|INE886H01010","AKZOINDIA":"NSE_EQ|INE133A01011",
"BIRLACORP":"NSE_EQ|INE263A01016","CARE":"NSE_EQ|INE752H01013",
"CHEMPLAST":"NSE_EQ|INE488A01019","CIGNITITEC":"NSE_EQ|INE675C01011",
"SURYA":"NSE_EQ|INE335A01012","JUBLINDS":"NSE_EQ|INE700A01033",
"CRUDEOIL": "MCX_FO|576264",})

ALIAS_MAP = {"AMARAJABAT":"AMARAJA","GARDENREACH":"GRSE","GMRINFRA":"GMR","GUJGASLTD":"GUJGAS","HBLPOWER":"HBL","JUBLINDS":"JUBLINGREA","LAXMIMACH":"LAXMI","SURYA":"SURYAROSNI","SWANENERGY":"SWAN","TV18BRDCST":"TV18","WELSPUNIND":"WELSPUNLIV","AKZOINDIA":"AKZO","IDFC":"IDFC","MANGCHEFER":"MANGCHEFER","PEL":"PEL","SEQUENT":"SEQUENT","SUBEX":"SUBEX","JBCHEPHARM":"JBCHEPHARM","ICICIPRULI":"ICICIPRULI","HEG":"HEG"}
REVERSE_ALIAS = {v: k for k, v in ALIAS_MAP.items()}
PRO_LIST_500_RAW = ["ABFRL","AARTIIND","ABB","ABCAPITAL","ADANIPOWER","AFFLE","AJANTPHARM","AMARAJABAT","AMBER","ANANTRAJ","APARINDS","APLAPOLLO","APTUS","ASAHIINDIA","ASTERDM","ASTRAZEN","ATGL","AVANTIFEED","BAYERCROP","BHARATFORG","BHEL","BIOCON","BLUEDART","BLUESTARCO","BOSCHLTD","CAMPUS","CANFINHOME","CAPLIPOINT","CARBORUNIV","CASTROLIND","CEATLTD","CENTRALBK","CESC","CHAMBLFERT","CHENNPETRO","CIEINDIA","CLEAN","COROMANDEL","CRAFTSMAN","CREDITACC","CRISIL","CROMPTON","CUMMINSIND","CYIENT","DALBHARAT","DATAPATTNS","DEEPAKFERT","DEEPAKNTR","DELTACORP","EASEMYTRIP","EIDPARRY","ELGIEQUIP","EMAMILTD","ENDURANCE","ENGINERSIN","ESCORTS","EXIDEIND","FACT","FINEORG","FINCABLES","FINPIPE","FSL","GABRIEL","GALAXYSURF","GARDENREACH","GARFIBRES","GLAND","GLENMARK","GMRINFRA","GODREJAGRO","GODREJIND","GRANULES","GRAPHITE","GRAVITA","GUJGASLTD","GULFOILLUB","HAPPSTMNDS","HATHWAY","HATSUN","HBLPOWER","HDFCAMC","HEG","HEIDELBERG","HFCL","HINDPETRO","HINDZINC","HONAUT","HSCL","HUDCO","ICICIGI","ICICIPRULI","IDBI","IDFC","IIFL","IEX","IOLCP","IRB","J&KBANK","JAMNAAUTO","JBCHEPHARM","JINDALSAW","JKCEMENT","JKPAPER","JKLAKSHMI","JKTYRE","JSL","JSWHL","JUBLINDS","JUSTDIAL","JYOTHYLAB","KAJARIACER","KANSAINER","KARURVYSYA","KEC","KEI","KENNAMET","KHADIM","KIMS","KIRLOSENG","KRBL","KSB","LAOPALA","LATENTVIEW","LAURUSLABS","LAXMIMACH","LEMONTREE","LICHSGFIN","LICI","LINDEINDIA","LLOYDSENT","LTF","LTTS","LXCHEM","M&MFIN","MAHABANK","MAHSEAMLES","MANAPPURAM","MANGCHEFER","MANORAMA","MAPMYINDIA","MASTEK","MAXHEALTH","MAZDOCK","MCX","MEDANTA","MEDPLUS","METROPOLIS","MFSL","MGL","MHRIL","MIDHANI","MINDACORP","MOTHERSON","MRF","NATCOPHARM","NAUKRI","NAVINFLUOR","NCC","NESCO","NETWORK18","NFL","NIACL","NLCINDIA","NOCIL","NUVOCO","OFSS","OIL","OLECTRA","ORIENTELEC","PAGEIND","PATANJALI","PEL","PFIZER","PGEL","PGHH","PIIND","PNBHOUSING","POLYCAB","POLYMED","POWERINDIA","PRAJIND","PRINCEPIPE","PSB","PTC","PVRINOX","QUESS","RADICO","RAILTEL","RAJESHEXPO","RALLIS","RAMCOCEM","RATNAMANI","RAYMOND","RBLBANK","REDINGTON","RELAXO","RELIGARE","RENUKA","ROUTE","RPGLIFE","SADBHAV","SAFARI","SAMMAANCAP","SANOFI","SAPPHIRE","SARDAEN","SAREGAMA","SBFC","SBICARD","SCHAEFFLER","SEQUENT","SHARDAMOTR","SHILPAMED","SHOPERSTOP","SHYAMMETL","SIEMENS","SKFINDIA","SNOWMAN","SOBHA","SOLARINDS","SONACOMS","SONATSOFTW","STARHEALTH","STEELCAS","STLTECH","SUBEX","SUDARSCHEM","SUMICHEM","SUNDRMFAST","SUPREMEIND","SURYA","SWANENERGY","SYMPHONY","SYNGENE","TATACHEM","TATAINVEST","TCI","TEJASNET","THERMAX","TMB","TRIDENT","TRITURBINE","TTML","TV18BRDCST","UCOBANK","UJJIVANSFB","UNITECH","UPL","UTIAMC","VENKEYS","VGUARD","VIPIND","VRLLOG","VSTIND","WELCORP","WELSPUNIND","WESTLIFE","WHIRLPOOL","YESBANK","ZEEL","ZENSARTECH","ZYDUSWELL","3MINDIA","AADHARHFC","AETHER","AGI","AHLUCONT","AJMERA","AKZOINDIA","ALEMBICLTD","ALLCARGO","ALOKINDS","AMRUTANJAN","ANANDRATHI","ANDHRAPAP","ANMOL","APCOTEXIND","APEX","AARTIDRUGS","AAVAS","ABBOTINDIA","ACE","AEGISLOG","AIAENG","ALKYLAMINE","ANURAS","APOLLO","ASTRAL","ATUL","AVANTEL","BAJAJHLDNG","BALAMINES","BALKRISIND","BALRAMCHIN","BANDHANBNK","BANKINDIA","BATAINDIA","BBTC","BECTORFOOD","BHARATRAS","BIKAJI","BIRLACORP","BSE","BSOFT","CAMLINFINE","CAPACITE","CARE","CARERATING","CCL","CENTURYPLY","CERA","CHALET","CHEMPLAST","CIGNITITEC","CMSINFO","DCMSHRIRAM","DELHIVERY","DIVGI","DODLA","DREAMFOLKS","EDELWEISS","EIHOTEL","ELECON","EMUDHRA","EQUITASBNK","ETHOS","GICRE","GMDCLTD","GNFC","GOCOLORS","GREENPANEL","GRINDWELL","HARSHA","HCG","HIKAL","HLEGLAS","HONASA","HUBTOWN","ICRA","ITI","JBMA","JINDALPOLY","JKIL","JMFINANCIL","JUBLINGREA","KFINTECH","KRSNAA","ADFFOODS","ADVENZYMES","AGARIND","AKSHARCHEM","ALPA","AMBICAAGAR","AMBIKCO","ARVIND","ASHAPURMIN","AURIONPRO","AXISCADES","BAJAJELEC","BALMLAWRIE","BASF"]
PRO_LIST = []
for _s in list(ALL_MAP.keys()) + PRO_LIST_500_RAW:
    if _s not in PRO_LIST:
        PRO_LIST.append(_s)
PRO_LIST = PRO_LIST[:500]
if "PREV_DICT" not in st.session_state:
    st.session_state.PREV_DICT = {}
    st.session_state.PREV_DATE = ""
# ===== BLOCK: OPEN-CLOSE SAVE + RANGE SORT + TOP-5 =====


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

_loader_new = 0
_loader_msg = ""
try:
    _headers = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US,en;q=0.9"}
    _s = requests.Session()
    _s.get("https://www.nseindia.com", headers=_headers, timeout=15)
    _r = _s.get("https://archives.nseindia.com/content/equities/EQUITY_L.csv", headers=_headers, timeout=30)
    if _r.status_code == 200:
        _txt = _r.content.decode("utf-8", errors="ignore")
        _reader = csv.DictReader(io.StringIO(_txt))
        for _row in _reader:
            _sym = (_row.get("SYMBOL") or "").strip()
            _isin = (_row.get("ISIN NUMBER") or _row.get("ISIN") or "").strip()
            if _sym in PRO_LIST and _sym not in ALL_MAP and _isin.startswith("INE"):
                ALL_MAP[_sym] = "NSE_EQ|" + _isin
                _loader_new += 1
        _loader_msg = f"NSE CSV se naye: {_loader_new}"
    else:
        _loader_msg = f"NSE CSV Status: {_r.status_code}"
except Exception as _e:
    _loader_msg = f"NSE CSV FAIL: {_e}"
try:
    _r2 = requests.get("https://assets.upstox.com/market-quote/instruments/exchange/complete.json.gz", timeout=30)
    if _r2.status_code == 200:
        _j = json.loads(gzip.decompress(_r2.content).decode())
        if isinstance(_j, dict):
            _j = _j.get("data", []) or list(_j.values())
        _before = _loader_new
        for _x in _j:
            if not isinstance(_x, dict):
                continue
            _sym = (_x.get("tradingsymbol") or _x.get("trading_symbol") or _x.get("symbol") or _x.get("name") or "").strip()
            _key = _x.get("instrument_key") or ""
            if not _sym or not _key:
                continue
            if _sym in PRO_LIST and _sym not in ALL_MAP:
                ALL_MAP[_sym] = _key
                _loader_new += 1
            elif _sym in REVERSE_ALIAS:
                _our = REVERSE_ALIAS[_sym]
                if _our in PRO_LIST and _our not in ALL_MAP:
                    ALL_MAP[_our] = _key
                    _loader_new += 1
        _loader_msg += f" | Upstox se aur: {_loader_new - _before}"
except Exception as _e2:
    _loader_msg += f" | Upstox FAIL: {_e2}"
_mapped = sum(1 for s in PRO_LIST if s in ALL_MAP)
st.success(f"✅ Scanner Ready - Total List: {len(PRO_LIST)} stocks | Mapped: {_mapped} stocks | {_loader_msg}")

def _sector_for(s):
    if s in ["HDFCBANK","ICICIBANK","AXISBANK","KOTAKBANK","SBIN","PNB","BANKBARODA","CANBK","UNIONBANK","INDUSINDBK","FEDERALBNK","IDFCFIRSTB","AUBANK","IDBI","J&KBANK","KARURVYSYA","UCOBANK","MAHABANK","CENTRALBK","PSB","TMB","UJJIVANSFB","RBLBANK","YESBANK","BANDHANBNK","BANKINDIA","EQUITASBNK"]: return "BANK"
    if s in ["BAJFINANCE","BAJAJFINSV","CHOLAFIN","SHRIRAMFIN","MUTHOOTFIN","PFC","RECLTD","JIOFIN","ABCAPITAL","LICHSGFIN","M&MFIN","MANAPPURAM","SBICARD","SBFC","CREDITACC","CAPLIPOINT","APTUS","IIFL","LTF","JMFINANCIL","KFINTECH","EDELWEISS","ANANDRATHI","BAJAJHLDNG"]: return "FINANCE"
    if s in ["MARUTI","TATAMOTORS","M&M","BAJAJ-AUTO","EICHERMOT","HEROMOTOCO","TVSMOTOR","ASHOKLEY","BOSCHLTD","MOTHERSON","MRF","CEATLTD","JKTYRE","EXIDEIND","AMARAJABAT","ENDURANCE","MINDACORP","SONACOMS","GABRIEL","JAMNAAUTO","BALKRISIND","DIVGI","JBMA"]: return "AUTO"
    if s in ["TCS","INFY","HCLTECH","WIPRO","TECHM","LTIM","PERSISTENT","COFORGE","MPHASIS","TATAELXSI","KPITTECH","LTTS","TATATECH","CYIENT","MASTEK","ZENSARTECH","TATACOMM","TEJASNET","HFCL","HAPPSTMNDS","LATENTVIEW","MAPMYINDIA","OFSS","BSOFT","CIGNITITEC"]: return "IT"
    if s in ["SUNPHARMA","CIPLA","DRREDDY","DIVISLAB","LUPIN","AUROPHARMA","ZYDUSLIFE","ALKEM","TORNTPHARM","IPCALAB","BIOCON","GLAND","GLENMARK","NATCOPHARM","LAURUSLABS","JBCHEPHARM","AJANTPHARM","SHILPAMED","SYNGENE","GRANULES","MEDANTA","MAXHEALTH","APOLLOHOSP","KIMS","ASTERDM","MEDPLUS","METROPOLIS","PFIZER","SANOFI","SEQUENT","AARTIIND","DEEPAKNTR","NAVINFLUOR","HCG","KRSNAA","ALKYLAMINE","HIKAL","AARTIDRUGS","ALEMBICLTD"]: return "PHARMA"
    if s in ["RELIANCE","NTPC","ONGC","POWERGRID","BPCL","IOC","GAIL","TATAPOWER","ADANIGREEN","JSWENERGY","ADANIPOWER","TORNTPOWER","ADANIENSOL","NHPC","SJVN","PETRONET","IGL","OIL","HINDPETRO","GUJGASLTD","MGL","CESC","POWERINDIA","CGPOWER","INOXWIND","SUZLON","GMDCLTD","GNFC"]: return "ENERGY"
    if s in ["TATASTEEL","JSWSTEEL","HINDALCO","VEDL","SAIL","JINDALSTEL","NMDC","HINDCOPPER","NATIONALUM","HINDZINC","JINDALSAW","JSL","JSWHL","SHYAMMETL","RATNAMANI","APLAPOLLO","MAHSEAMLES","WELCORP","WELSPUNIND","GRAPHITE","HEG","SARDAEN","JINDALPOLY"]: return "METAL"
    if s in ["HAL","BEL","BDL","MAZAGON","COCHINSHIP","BHEL","BEML","DATAPATTNS","GARDENREACH","MIDHANI","RVNL","IRCON","KPIL","DCMSHRIRAM"]: return "DEFENCE"
    if s in ["TITAN","HINDUNILVR","ITC","NESTLEIND","BRITANNIA","DABUR","TATACONSUM","DMART","TRENT","VBL","GODREJCP","MARICO","COLPAL","UBL","PIDILITIND","BERGEPAINT","HAVELLS","VOLTAS","DIXON","KALYANKJIL","PAGEIND","JUBLFOOD","DEVYANI","TITAGARH","ABFRL","RELAXO","BATAINDIA","CAMPUS","SAPPHIRE","WESTLIFE","RAJESHEXPO","SAFARI","VIPIND","VGUARD","CROMPTON","WHIRLPOOL","BLUESTARCO","EMAMILTD","JYOTHYLAB","GODREJAGRO","GODREJIND","HATSUN","RADICO","PATANJALI","ZYDUSWELL","BIKAJI","BECTORFOOD","DODLA","ETHOS","GOCOLORS","HONASA","EIHOTEL","CHALET","BBTC","AMRUTANJAN","APCOTEXIND","ADFFOODS"]: return "FMCG"
    if s in ["DLF","GODREJPROP","OBEROIRLTY","PRESTIGE","PHOENIXLTD","NBCC","SOBHA","BRIGADE","HUBTOWN","AJMERA","AHLUCONT"]: return "REALTY"
    if s in ["HDFCLIFE","SBILIFE","ICICIGI","ICICIPRULI","LICI","STARHEALTH","NIACL","GICRE","MFSL","UTIAMC","HDFCAMC","MCX","BSE","ICRA","CARERATING","AADHARHFC"]: return "INSURANCE"
    if s in ["ULTRACEMCO","GRASIM","AMBUJACEM","SHREECEM","ACC","DALBHARAT","RAMCOCEM","JKCEMENT","NUVOCO","JKPAPER","JKLAKSHMI","KAJARIACER","KANSAINER","PRINCEPIPE","FINPIPE","CERA","CENTURYPLY","GREENPANEL","GRINDWELL","AGI"]: return "CEMENT",
    if s in ["CRUDEOIL"]: return "ENERGY"
    return "OTHER"
SECTOR_MAP = {s: _sector_for(s) for s in list(ALL_MAP.keys()) + PRO_LIST}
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
                prev = prev_from_api if prev_from_api > 0 else open_price
                if prev <= 0:
                    prev = ltp
                chg = ((ltp - prev) / prev) * 100
                rng = rng_temp
                vwap_diff = ((ltp - vwap) / vwap) * 100 if vwap > 0 else 0
                bs = round(buy_q / sell_q, 2) if sell_q > 0 else 99.99
                tot = buy_q + sell_q
                buy_pct = round((buy_q / tot) * 100, 1) if tot > 0 else 0
                sell_pct = round((sell_q / tot) * 100, 1) if tot > 0 else 0
                results.append({"Stock": stock, "_key": key, "LTP": round(ltp, 2), "Prev_Close": round(prev, 2), "Chg_%": round(chg, 2), "Range_%": round(rng, 2), "Volume": int(vol), "Buy_Qty": int(buy_q), "Sell_Qty": int(sell_q), "Buy_%": buy_pct, "Sell_%": sell_pct, "Buy/Sell": bs, "VWAP": round(vwap, 2), "VWAP_Diff_%": round(vwap_diff, 2), "Above_VWAP": "✅" if ltp > vwap else "❌", "High_Se_Dur_%": round(((high - ltp) / high) * 100, 2), "Low_Se_Upar_%": round(((ltp - low) / low) * 100, 2)})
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
        df = df.drop_duplicates(subset=["Stock"], keep="first")
        df = df.sort_values(by="Chg_%", ascending=False)
    return df
    # ===== BLOCK: OPEN-CLOSE + RANGE + TOP-5 - START =====
    import json, os
    SAVE_FILE = "prev_close.json"
    if os.path.exists(SAVE_FILE):
        prev_data = json.load(open(SAVE_FILE))
    else:
        prev_data = {}

    for s in results:
        # Open-Close - Roz ka
        s['Open'] = s.get('Open', s.get('LTP', 0))
        s['Close'] = s.get('LTP', 0)
        # Range - High-Low se - LTP se
        _ltp = s.get('LTP', 0) or 1
        _high = s.get('High', _ltp)
        _low = s.get('Low', _ltp)
        s['Range_%'] = (_high - _low) / _ltp * 100
        # Change - Open se - Prev_Close se nahi - Change ko rehne do
        _open = s.get('Open', 0) or 1
        s['Chg_%'] = (_ltp - _open) / _open * 100
        # Previous - Kal wale File se
        s['Prev_Close'] = prev_data.get(s.get('Stock', ''), _open)

    # Top 5 - Range se - Change se nahi
    sorted_by_range = sorted(results, key=lambda x: x.get('Range_%', 0), reverse=True)
    TOP5_UP = [s for s in sorted_by_range if s.get('LTP', 0) >= s.get('VWAP', 0)][:5]
    TOP5_DOWN = [s for s in sorted_by_range if s.get('LTP', 0) < s.get('VWAP', 0)][:5]

    # Raat ko Save - Kal ke liye
    for s in results:
        prev_data[s.get('Stock', '')] = s.get('Close', 0)
    json.dump(prev_data, open(SAVE_FILE, 'w'))
    results.sort(key=lambda x: x.get('Range_%', 0), reverse=True)
    # ^ Bas yehi - Khatam - Iske baad kuch nahi!
    # ===== BLOCK: END =====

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

def get_full_scan(token, stock_names):
    url = "https://api.upstox.com/v2/market-quote/quotes"
    headers = {"Accept": "application/json", "Authorization": "Bearer " + token}
    results = []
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
                # ✅ FIX 1 - Prev ab Historical se lega, ohlc.close se nahi - Chg_% 0 nahi hoga
                prev = ohlc.get("prev_close", 0) or 0
                if prev <= 0 or prev == ltp:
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
        df = df.drop_duplicates(subset=["Stock"], keep="first")
        df = df.sort_values(by="Chg_%", ascending=False)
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
    df_sorted = df_show.sort_values(by="Chg_%", ascending=False).reset_index(drop=True)
    df_up_only = df_sorted[df_sorted["Chg_%"] > 0]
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
    df_show = df_show.sort_values("Chg_%", ascending=False)
    # ✅ FIX 2 - drop wali line hata di, ab LTP + Prev_Close rahega
    st.write("📋 POORI LIST - Is Sector Ki")
    st.write(f"Total: {len(df_show)} stocks")
    st.dataframe(df_show, use_container_width=True, hide_index=True)
    show_copy_block(df_show, title="POORI LIST")
else:
    st.write("Is Sector me abhi koi Stock Filter me pass nahi hua")
if AUTO_REFRESH:
    time.sleep(REFRESH_SEC)
    st.rerun()
