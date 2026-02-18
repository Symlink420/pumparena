import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import random
import time
from dataclasses import dataclass

st.set_page_config(page_title="PumpArena", page_icon="🏟️", layout="wide")

# =============== PREMIUM CYBERPUNK CSS ===============
st.markdown("""
<style>
    .main {background: linear-gradient(135deg, #0a0a0f 0%, #1a0033 100%); color: white;}
    .stApp {background: transparent;}
    h1 {font-size: 3.8rem !important; font-weight: 900; background: linear-gradient(90deg, #22c55e, #a855f7); -webkit-background-clip: text; -webkit-text-fill-color: transparent;}
    .glass {background: rgba(255,255,255,0.06); backdrop-filter: blur(16px); border: 1px solid rgba(255,255,255,0.12); border-radius: 24px;}
    .neon-btn {background: linear-gradient(90deg, #22c55e, #a855f7) !important; color: black !important; font-weight: bold; border: none; box-shadow: 0 0 30px #22c55e;}
    .neon-btn:hover {box-shadow: 0 0 50px #a855f7, 0 0 70px #22c55e; transform: scale(1.03);}
    .agent-card {transition: all 0.3s; border-radius: 20px;}
    .agent-card:hover {transform: translateY(-8px); box-shadow: 0 20px 40px rgba(168, 85, 247, 0.3);}
</style>
""", unsafe_allow_html=True)

st.title("🏟️ PumpArena")
st.markdown("**Local AI Memecoin Trading Arena** — 100% offline • zero risk • 2026 vibes")

@dataclass
class AgentConfig:
    name: str
    strategy: str
    aggressiveness: float
    max_buy_sol: float

# Sidebar - clean glass controls
with st.sidebar:
    st.markdown('<div class="glass p-6">', unsafe_allow_html=True)
    st.header("⚙️ Global Settings")
    
    volatility = st.slider("Market Volatility", 0.0, 0.25, 0.09, 0.01, help="How wild the price swings")
    fee = st.slider("Trading Fee %", 0.0, 0.05, 0.01, 0.001)
    curve_k = st.slider("Bonding Curve Steepness", 1e-10, 5e-9, 1e-9, 1e-10, format="%.1e")
    live_speed = st.slider("Battle Speed (seconds)", 0.0, 0.3, 0.04, 0.01)
    rounds = st.slider("Total Rounds", 50, 800, 350, 10)

    st.divider()
    st.subheader("Quick Presets")
    cols = st.columns(4)
    if cols[0].button("Chaos", use_container_width=True):
        volatility, fee, curve_k, live_speed, rounds = 0.19, 0.018, 2.8e-9, 0.02, 220
    if cols[1].button("Slow Burn", use_container_width=True):
        volatility, fee, curve_k, live_speed, rounds = 0.04, 0.005, 0.7e-9, 0.15, 550
    if cols[2].button("Whale War", use_container_width=True):
        volatility, fee, curve_k, live_speed, rounds = 0.11, 0.022, 1.6e-9, 0.07, 420
    if cols[3].button("Random", use_container_width=True):
        volatility = random.uniform(0.05, 0.22)
        fee = random.uniform(0.005, 0.03)
        curve_k = random.uniform(0.5e-9, 3e-9)
        live_speed = random.uniform(0.02, 0.15)
        rounds = random.randint(200, 650)
    st.markdown('</div>', unsafe_allow_html=True)

# Agent Setup - 5 beautiful cards
st.subheader("Agent Setup")
agent_configs = []
cols = st.columns(5)
for i, col in enumerate(cols):
    with col:
        with st.container():
            st.markdown(f'<div class="glass agent-card p-6">', unsafe_allow_html=True)
            name = st.text_input("Name", value=f"Agent_{i+1}", key=f"name_{i}")
            strategy = st.selectbox("Strategy", ["Sniper", "Hodler", "Momentum", "Whale", "Chaotic"], key=f"strat_{i}")
            agg = st.slider("Aggressiveness", 0.1, 1.0, 0.55 + i*0.09, 0.05, key=f"agg_{i}")
            buy_size = st.slider("Max Buy (SOL)", 50, 800, 260 - i*25, 10, key=f"buy_{i}")
            st.markdown('</div>', unsafe_allow_html=True)
            agent_configs.append(AgentConfig(name, strategy, agg, buy_size))

# Big glowing start button
if st.button("🚀 START LIVE BATTLE", type="primary", use_container_width=True):
    # ==================== SIMULATION ====================
    class Simulator:
        def __init__(self):
            self.price = 0.000001
            self.price_history = [self.price]
            self.agent_portfolios = {}

        def step(self, agents):
            self.price *= (1 + random.gauss(0, volatility))
            if self.price < 1e-7: self.price = 1e-7
            self.price_history.append(self.price)

            for agent in agents:
                action, amount = self.decide(agent)
                if action == "buy" and agent.cash > 50:
                    amount = min(amount, agent.cash)
                    tokens = (amount / self.price) * (1 - fee)
                    agent.position += tokens
                    agent.cash -= amount
                elif action == "sell" and agent.position > 0:
                    tokens = agent.position * random.uniform(0.3, 0.8)
                    proceeds = tokens * self.price * (1 - fee)
                    agent.position -= tokens
                    agent.cash += proceeds

            for a in agents:
                total = a.cash + a.position * self.price
                if a.name not in self.agent_portfolios:
                    self.agent_portfolios[a.name] = [10000]
                self.agent_portfolios[a.name].append(total)

        def decide(self, agent):
            if agent.strategy == "Sniper" and len(self.price_history) < 50 and random.random() < 0.85 * agent.aggressiveness:
                return "buy", random.uniform(80, agent.max_buy_sol)
            elif agent.strategy == "Hodler":
                return "buy", random.uniform(30, agent.max_buy_sol*0.6) if len(self.price_history) < 100 else ("sell", 0.25)
            elif agent.strategy == "Momentum":
                return "buy", random.uniform(50, agent.max_buy_sol*agent.aggressiveness) if random.random() < 0.65 else ("sell", 0.6)
            elif agent.strategy == "Whale":
                return "buy", random.uniform(150, agent.max_buy_sol) if random.random() < 0.75 else ("sell", 0.4)
            else:  # Chaotic
                return random.choice(["buy", "sell"]), random.uniform(20, agent.max_buy_sol)

    sim = Simulator()
    agents = [type('obj', (object,), {'name':a.name, 'strategy':a.strategy, 'aggressiveness':a.aggressiveness, 'max_buy_sol':a.max_buy_sol, 'cash':10000.0, 'position':0.0})() for a in agent_configs]

    price_chart = st.empty()
    portfolio_chart = st.empty()
    leaderboard = st.empty()
    status = st.empty()
    progress = st.progress(0)

    for step in range(rounds):
        sim.step(agents)

        # Price chart
        fig_p = go.Figure()
        fig_p.add_trace(go.Scatter(y=sim.price_history, line=dict(color="#22c55e", width=4), name="Price"))
        fig_p.update_layout(title="Live Memecoin Price", template="plotly_dark", height=380, margin=dict(l=0,r=0,t=40,b=0))
        price_chart.plotly_chart(fig_p, use_container_width=True)

        # Portfolio chart
        fig_port = go.Figure()
        for name, vals in sim.agent_portfolios.items():
            fig_port.add_trace(go.Scatter(y=vals, name=name, line=dict(width=3)))
        fig_port.update_layout(title="Portfolio Values Over Time", template="plotly_dark", height=380, margin=dict(l=0,r=0,t=40,b=0))
        portfolio_chart.plotly_chart(fig_port, use_container_width=True)

        # Leaderboard
        sorted_agents = sorted(agents, key=lambda a: a.cash + a.position * sim.price, reverse=True)
        data = [{"Agent": a.name, "Strategy": a.strategy, "Cash": round(a.cash,2), "Tokens": round(a.position,4), "Total SOL": round(a.cash + a.position * sim.price, 2)} for a in sorted_agents]
        leaderboard.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

        status.success(f"🏆 Current leader: **{sorted_agents[0].name}** — **{round(sorted_agents[0].cash + sorted_agents[0].position * sim.price, 2):,} SOL**")
        progress.progress((step + 1) / rounds)
        time.sleep(live_speed)

    # Winner
    winner = max(agents, key=lambda a: a.cash + a.position * sim.price)
    st.balloons()
    st.success(f"🎉 FINAL WINNER: **{winner.name}** with **{round(winner.cash + winner.position * sim.price, 2):,} SOL**")
    
    st.code(f"""# Winning agent from PumpArena
class {winner.name.replace(" ", "_")}:
    def act(self, price, time):
        # Strategy: {winner.strategy}
        return "buy", {winner.max_buy_sol} if time < 60 else ("sell", 0.75)
""", language="python")

st.caption("Made for fun in 2026 • 100% local • Zero risk")