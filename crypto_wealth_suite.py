import streamlit as st
import pandas as pd
import yfinance as yf
import numpy as np
import math
from scipy.stats import norm

st.set_page_config(page_title="Crypto Wealth Suite", layout="wide")
st.title("CRYPTO WEALTH SUITE")
st.markdown("**By OLUYOMI ABAYOMI E. O. | Data, Web3, Audio - Analyst | Actuary Insight**")
st.markdown("Author of *Misplaced Wealth: The $10 Trillion The World Throws Away*")
st.divider()

tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
    "📊 1. Price Dashboard", "💼 2. Portfolio", "🌍 3. Misplaced Wealth",
    "⚠️ 4. Leverage & SL", "🔥 5. Liquidation", "🎲 6. Risk of Ruin",
    "🧮 7. Options", "💸 8. Funding Killer"
])

with tab1:
    st.header("1. Live Price Dashboard")
    st.write("Key Levels: $45,000 | $52,000 | $57,250 | $62,100 | $200,000 | $1,000,000")
    coins = {"Bitcoin (BTC)": "BTC-USD", "Ethereum (ETH)": "ETH-USD", "Solana (SOL)": "SOL-USD"}
    cols = st.columns(3)
    for i, (name, ticker) in enumerate(coins.items()):
        try:
            df = yf.download(ticker, period="1d", interval="15m", progress=False)
            price = float(df['Close'].iloc[-1].item())
            cols[i].metric(name, f"${price:,.2f}")
        except:
            cols[i].metric(name, "Loading...")
    try:
        btc = yf.download("BTC-USD", period="6mo", progress=False)
        st.line_chart(btc['Close'])
    except:
        st.warning("Price feed loading...")

with tab2:
    st.header("2. Portfolio Tracker")
    if 'portfolio' not in st.session_state:
        st.session_state.portfolio = pd.DataFrame([
            {"Coin": "BTC", "Amount": 0.5, "Buy Price": 45000},
            {"Coin": "ETH", "Amount": 2.0, "Buy Price": 2500},
        ])
    edited = st.data_editor(st.session_state.portfolio, num_rows="dynamic", use_container_width=True, key="portfolio_editor")
    st.session_state.portfolio = edited
    prices = {"BTC": 60271, "ETH": 2800, "SOL": 145}
    try:
        for sym, tick in [("BTC","BTC-USD"),("ETH","ETH-USD"),("SOL","SOL-USD")]:
            d = yf.download(tick, period="1d", progress=False)
            prices[sym] = float(d['Close'].iloc[-1].item())
    except:
        pass
    total_in, total_now = 0, 0
    rows = []
    for _, r in edited.iterrows():
        coin = str(r['Coin']).upper(); amt=float(r['Amount'] or 0); buy=float(r['Buy Price'] or 0)
        cur = prices.get(coin, buy); invested=amt*buy; now=amt*cur
        total_in+=invested; total_now+=now
        rows.append({"Coin":coin,"Invested":invested,"Now":now,"P&L":now-invested,"ROI %":((now-invested)/invested*100) if invested else 0})
    c1,c2,c3 = st.columns(3)
    c1.metric("Invested", f"${total_in:,.2f}"); c2.metric("Now", f"${total_now:,.2f}"); c3.metric("P&L", f"${total_now-total_in:,.2f}")
    st.dataframe(pd.DataFrame(rows), use_container_width=True)

with tab3:
    st.header("3. Misplaced Crypto Wealth")
    st.markdown("- **~3.7M BTC lost forever**\n- **~$140B in lost BTC**\n- **~20% wallets inaccessible**\n- Same story as book: *$10 Trillion Thrown Away*")
    lost = st.slider("Lost BTC (Millions)", 1.0, 5.0, 3.7, key="tab3_lost")
    bp = st.number_input("BTC Price ($)", value=60271, key="tab3_btc_price")
    st.metric("Value of Lost BTC", f"${lost*1000000*bp:,.0f}")

with tab4:
    st.header("4. Actuary Leverage & SL Calculator")
    col1, col2 = st.columns(2)
    with col1:
        capital = st.number_input("Capital ($)", value=50000, key="tab4_capital")
        entry = st.number_input("Entry ($)", value=45000, key="tab4_entry")
        leverage = st.number_input("Leverage (x)", value=20, key="tab4_leverage")
        target = st.number_input("Target ($)", value=200000, key="tab4_target")
    with col2:
        sl_pct = st.number_input("SL % Below Entry", value=1.0, key="tab4_sl")
        p_touch = st.slider("P(Touch $45k) %", 0, 100, 42, key="tab4_p_touch")
        p_200 = st.slider("P(Reach Target | Touch) %", 0, 100, 35, key="tab4_p_target")
        p_surv = st.slider("P(Survive Leverage) %", 0, 100, 8, key="tab4_p_surv")
    position = capital*leverage; btc_amt = position/entry if entry else 0
    profit = (btc_amt*target)-position; roi = profit/capital*100 if capital else 0
    sl_price = entry*(1-sl_pct/100); loss_sl = position*(sl_pct/100)
    liq = entry*(1-1/leverage) if leverage else 0
    p_succ = (p_touch/100)*(p_200/100)*(p_surv/100)
    ev = p_succ*profit - (1-p_succ)*capital
    a,b,c,d = st.columns(4)
    a.metric("Position", f"${position:,.0f}"); b.metric("BTC", f"{btc_amt:.2f}"); c.metric("Profit if Target", f"${profit:,.0f}", f"{roi:.1f}%"); d.metric("Liquidation", f"${liq:,.0f}")
    a2,b2,c2 = st.columns(3)
    a2.metric("SL Price", f"${sl_price:,.0f}"); b2.metric("Loss if SL", f"-${loss_sl:,.0f}"); c2.metric("Remaining", f"${capital-loss_sl:,.0f}")
    st.metric("Joint Prob Success", f"{p_succ*100:.2f}%"); st.metric("Expected Value", f"${ev:,.0f}")
    if sl_pct <= 2 and leverage >= 10:
        st.error("DANGER: SL inside BTC noise. >80% chance stopped out.")
    elif leverage >= 10:
        st.warning("HIGH RISK: 20x = 5% to liquidation.")

with tab5:
    st.header("5. Liquidation Heatmap")
    cp = st.number_input("Current BTC Price", value=60271, key="tab5_price")
    df_liq = pd.DataFrame({"Price":[42750,45000,52000,57250,62100,70000,100000,200000],"Intensity":[95,90,75,88,60,50,40,30]})
    st.bar_chart(df_liq.set_index("Price"))
    st.error("If BTC falls to $42,750, 20x longs from $45k liquidated.")

with tab6:
    st.header("6. Risk of Ruin - 1,000 Simulations")
    sim_lev = st.number_input("Leverage", value=20, key="tab6_leverage")
    sim_days = st.slider("Hold Days", 1, 365, 30, key="tab6_days")
    sims = st.slider("Simulations", 100, 2000, 1000, key="tab6_sims")
    if st.button("Run Simulations", key="tab6_run"):
        np.random.seed(42); ruin=0; liq_drop=1/sim_lev
        for _ in range(sims):
            daily = np.random.normal(0.001, 0.04, sim_days)
            if daily.min() < -liq_drop: ruin+=1
        st.metric("Prob of Ruin", f"{ruin/sims*100:.1f}%"); st.metric("Prob Survival", f"{100-ruin/sims*100:.1f}%")

with tab7:
    st.header("7. BTC Options - Black-Scholes")
    S = st.number_input("Spot (S)", value=60271, key="tab7_S")
    K = st.number_input("Strike (K)", value=200000, key="tab7_K")
    T = st.number_input("Time Years", value=1.0, key="tab7_T")
    r = st.number_input("Rate", value=0.05, key="tab7_r")
    sigma = st.number_input("Volatility", value=0.80, key="tab7_vol")
    if S>0 and K>0 and T>0:
        d1 = (math.log(S/K)+(r+0.5*sigma**2)*T)/(sigma*math.sqrt(T)); d2=d1-sigma*math.sqrt(T)
        call = S*norm.cdf(d1)-K*math.exp(-r*T)*norm.cdf(d2); put = K*math.exp(-r*T)*norm.cdf(-d2)-S*norm.cdf(-d1)
        st.metric("Call Price", f"${call:,.2f}"); st.metric("Put Price", f"${put:,.2f}")
        st.write("Pros bet on $1M with options, not 20x leverage - no liquidation.")

with tab8:
    st.header("8. Funding Fee Killer")
    f_cap = st.number_input("Capital", value=50000, key="tab8_capital")
    f_lev = st.number_input("Leverage", value=20, key="tab8_leverage")
    f_rate = st.number_input("Funding per 8h (%)", value=0.01, key="tab8_rate")
    f_days = st.slider("Hold Days", 1, 3650, 365, key="tab8_days")
    pos_f = f_cap*f_lev; total_f = pos_f*(f_rate/100)*(f_days*3)
    st.metric("Total Funding Paid", f"${total_f:,.0f}"); st.metric("Capital Left", f"${f_cap-total_f:,.0f}")
    if f_cap-total_f <= 0:
        st.error("Funding alone eats ALL capital. 20x can NEVER hold to $1M in 10 years.")
