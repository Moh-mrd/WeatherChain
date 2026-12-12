import base64
import pathlib

import numpy as np
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

from components.icons import icon, nav_css
from components.styles import CSS, H, head, kpi, style
from engine.markov import valid, forecast, stationary, simulate
from states import NAMES, ICON, COL, DEFAULT

st.set_page_config(page_title="WeatherChain", page_icon="🌦️", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)
N = len(NAMES)
LABEL = [f"{i} {n}" for i, n in zip(ICON, NAMES)]
PAGES = {"Dashboard": "dashboard", "Markov Visualization": "network", "Transition Matrix": "table",
         "Predictions": "trend", "Simulation": "play"}
st.markdown(nav_css(PAGES.values()), unsafe_allow_html=True)
st.session_state.setdefault("matrix", DEFAULT)
st.session_state.setdefault("version", 0)
for key, value in {"weather": 0, "bg": 0, "prev": 0, "run": 0}.items():
    st.session_state.setdefault(key, value)


weather_select = components.declare_component("weather_select", path=str(pathlib.Path(__file__).parent / "components" / "weather_select"))


@st.cache_data
def image(name):
    data = (pathlib.Path(__file__).parent / "assets" / f"{name.lower()}.jpg").read_bytes()
    return "data:image/jpeg;base64," + base64.b64encode(data).decode()


def background():
    ss = st.session_state
    if ss.weather != ss.bg:
        ss.prev, ss.bg = ss.bg, ss.weather
    cur, old = NAMES[ss.bg], NAMES[ss.prev]
    rain = '<div class="rain"></div>' if cur == "Rainy" else ""
    st.markdown(f'<style>@keyframes in-{cur}{{from{{opacity:0}}}}</style><div class="sky-layer" style="background-image:url({image(old)})"></div>'
                f'<div class="sky-layer" style="background-image:url({image(cur)});animation:in-{cur} 1.6s ease"></div>{rain}', unsafe_allow_html=True)


def html(s):
    st.markdown(H(s), unsafe_allow_html=True)


def plot(fig):
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def cards(values, sub):
    for k, col in enumerate(st.columns(N)):
        col.markdown(kpi(LABEL[k], f"{values[k]:.1%}", sub, values[k], COL[k]), unsafe_allow_html=True)


def today(key):
    pick = weather_select(names=NAMES, icons=ICON, index=st.session_state.weather, key=key, default=None)
    if pick and pick["n"] > st.session_state.get("picked", 0):
        st.session_state.picked, st.session_state.weather = pick["n"], int(pick["i"])
        st.rerun()
    return st.session_state.weather


def pct(v):
    return f"{round(float(v) * 100, 1):g}%"


def network(P, now):
    pos = np.array([[350, 160], [560, 470], [140, 470]], dtype=float)  # Sunny, Cloudy, Rainy
    mid, R = pos.mean(axis=0), 50
    unit = lambda v: v / np.linalg.norm(v)
    pt = lambda p: f"{p[0]:.0f} {p[1]:.0f}"
    defs = "".join(f'<marker id="arr{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="15" markerHeight="15" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L10 5L0 10z" style="fill:{COL[i]};stroke:none;animation:none"/></marker>' for i in range(N))
    edges, labels, nodes = "", "", ""
    for i in range(N):
        for j in range(N):
            if i == j:
                out = unit(pos[i] - mid)
                base = np.arctan2(out[1], out[0])
                ray = lambda off, r: pos[i] + r * np.array([np.cos(base + off), np.sin(base + off)])
                s, c1, c2, e = ray(-.6, R), ray(-.7, 150), ray(.7, 150), ray(.6, R + 3)
                d = f"M{pt(s)} C{pt(c1)} {pt(c2)} {pt(e)}"
                lab = (s + e) / 8 + 3 * (c1 + c2) / 8
            else:
                u = unit(pos[j] - pos[i])
                c = (pos[i] + pos[j]) / 2 + 80 * np.array([-u[1], u[0]])
                s, e = pos[i] + R * unit(c - pos[i]), pos[j] + (R + 3) * unit(c - pos[j])
                d = f"M{pt(s)} Q{pt(c)} {pt(e)}"
                lab = s / 4 + c / 2 + e / 4
            x, y = lab
            edges += f'<path d="{d}" stroke="{COL[i]}" stroke-width="{1.5 + 3 * P[i, j]:.1f}" opacity="{.95 if P[i, j] > 0 else .25}" marker-end="url(#arr{i})" style="stroke-dasharray:{"none" if i != j else "7 5"}"/>'
            if P[i, j] > 0:
                edges += f'<circle r="{6 if i == now else 3}" fill="{COL[i] if i == now else "#fff"}"><animateMotion dur="{1.5 + 2 * (1 - P[i, j]):.1f}s" repeatCount="indefinite" path="{d}"/></circle>'
            labels += f'<rect x="{x - 31:.0f}" y="{y - 14:.0f}" width="62" height="28" rx="9" fill="#0B1020" stroke="{COL[i]}"/><text x="{x:.0f}" y="{y + 5:.0f}" style="font-size:15px">{pct(P[i, j])}</text>'
    for i, (x, y) in enumerate(pos):
        ring = f'<circle class="ring" cx="{x:.0f}" cy="{y:.0f}" r="{R}" stroke="{COL[i]}"/>' if i == now else ""
        nodes += (f'{ring}<circle cx="{x:.0f}" cy="{y:.0f}" r="{R}" fill="#0B1020" stroke="{COL[i]}" stroke-width="4"/>'
                  f'<svg x="{x - 16:.0f}" y="{y - 30:.0f}" width="32" height="32">{ICON[i]}</svg><text x="{x:.0f}" y="{y + 24:.0f}">{NAMES[i]}</text>')
    return f'<svg class="net" style="max-width:760px" viewBox="0 0 700 570" role="img" aria-label="Directed graph of all weather transitions"><defs>{defs}</defs>{edges}{nodes}{labels}</svg>'


with st.sidebar:
    html('<div class="brand"><div class="logo">' + icon("rain", "#60C5FA") + '</div><div><b>WeatherChain</b><small>Markov chain simulator</small></div></div>')
    page = st.radio("Navigation", list(PAGES), label_visibility="collapsed")

P = np.array(st.session_state.matrix, dtype=float) / 100
pi = stationary(P)

background()
idx = list(PAGES).index(page)
st.markdown(f"<style>.block-container{{animation:page{idx} .7s ease}}@keyframes page{idx}{{from{{opacity:0;top:18px}}to{{opacity:1;top:0}}}}</style>", unsafe_allow_html=True)

if page == "Dashboard":
    now = today("dash")
    nxt = int(P[now].argmax())
    title = ["Sunny<br>with warm sunshine", "Cloudy<br>with grey skies", "Rainy<br>with storm clouds"][now]
    left, right = st.columns([2.1, 1], gap="large")
    with left:
        html(f'<span class="tag">Weather forecast</span><div class="head">{title}</div><div class="sub">Starting from a {NAMES[now].lower()} day, the most likely weather tomorrow is <b>{NAMES[nxt]}</b> ({pct(P[now, nxt])}). Tomorrow depends only on today.</div>')
    with right:
        for k in range(N):
            html(f'<div class="glass side" style="height:auto"><div style="flex:1"><small>Tomorrow</small>{LABEL[k]}<div class="bar"><i style="width:{P[now, k] * 100:.1f}%;background:{COL[k]}"></i></div></div><b>{pct(P[now, k])}</b></div>')
    d = forecast(P, now, 6)
    xs = [70 + 143 * t for t in range(7)]
    ys = [175 - 90 * d[t].max() for t in range(7)]
    curve = f"M0 {ys[0]:.0f} L{xs[0]} {ys[0]:.0f}" + "".join(f" C{xs[t-1]+70} {ys[t-1]:.0f} {xs[t]-70} {ys[t]:.0f} {xs[t]} {ys[t]:.0f}" for t in range(1, 7)) + f" L1000 {ys[6]:.0f}"
    marks = "".join(f'<svg x="{x - 14}" y="{y - 68:.0f}" width="28" height="28">{ICON[d[t].argmax()]}</svg><text x="{x}" y="{y - 18:.0f}" style="font-size:18px">{d[t].max():.0%}</text><circle cx="{x}" cy="{y:.0f}" r="{8 if t == 0 else 4}" fill="#fff"/><text x="{x}" y="222">{"Today" if t == 0 else f"Day +{t}"}</text>' for t, (x, y) in enumerate(zip(xs, ys)))
    html(f'<div class="wave"><svg viewBox="0 0 1000 235" role="img" aria-label="Most likely weather over six days"><path d="{curve} L1000 195 L0 195Z" fill="rgba(255,255,255,.10)"/><path class="line" d="{curve}" fill="none" stroke="#fff" stroke-width="2.5"/>{marks}</svg></div>')
    st.caption("Curve: probability of the most likely weather on each day, from π(0)Pⁿ.")
    st.subheader("Long-run distribution")
    html('<div class="glass"><div class="stack">' + "".join(f'<i style="width:{pi[k]*100:.2f}%;background:{COL[k]}"></i>' for k in range(N)) +
         '</div><div class="legend">' + "".join(f'<span>{LABEL[k]} <b>{pi[k]:.1%}</b></span>' for k in range(N)) + '</div></div>')
    st.latex(r"\pi = \pi P, \qquad \sum_i \pi_i = 1")
    st.caption("Université de Batna 2, Computer Science, 2026/2027. Probabilities are sample values, not real weather data.")

elif page == "Transition Matrix":
    html(head("Probabilities (%)", "Transition Matrix", "Row: today. Column: tomorrow. Edit the values, then save. Each row must total 100%."))
    values = []
    with st.container(key="matrix"):
        widths = [1.3, 1, 1, 1, 1]
        for col, text in zip(st.columns(widths), ["Today \u2193  Tomorrow \u2192"] + LABEL + ["Row total"]):
            col.markdown(f'<div class="th">{text}</div>', unsafe_allow_html=True)
        for i, name in enumerate(NAMES):
            cols = st.columns(widths, vertical_alignment="center")
            cols[0].markdown(f'<div class="rh" style="border-color:{COL[i]}">{LABEL[i]}</div>', unsafe_allow_html=True)
            row = [cols[j + 1].number_input(f"{name} to {NAMES[j]} (%)", 0.0, 100.0, float(st.session_state.matrix[i][j]), 1.0, "%.2f",
                                            key=f"m{st.session_state.version}_{i}_{j}", label_visibility="collapsed") for j in range(N)]
            values.append(row)
            ok = valid([row])
            cols[-1].markdown(f'<div class="total {"ok" if ok else "bad"}">{sum(row):g}% {"✓" if ok else "!"}</div>', unsafe_allow_html=True)
    for i, row in enumerate(values):
        if not valid([row]):
            st.warning(f"{NAMES[i]} row totals {sum(row):g}%. It must equal 100% before you can save.")
    if values != [[float(v) for v in r] for r in st.session_state.matrix]:
        st.info("Unsaved changes. Other pages use the saved matrix.")
    a, b = st.columns(2)
    if a.button("Save matrix", disabled=not valid(values)):
        st.session_state.matrix = values
        st.session_state.version += 1
        st.rerun()
    if b.button("Reset to sample values"):
        st.session_state.matrix = DEFAULT
        st.session_state.version += 1
        st.rerun()

elif page == "Predictions":
    html(head("Forecast", "Predictions", "Probabilities n days ahead: μₙ = μ₀Pⁿ. Press Play to watch them evolve."))
    a, b = st.columns(2)
    with a:
        start = today("pred")
    n = b.slider("Days ahead", 1, 30, 7)
    d = forecast(P, start, n)
    cards(d[-1], f"on day {n}")
    bar = lambda t: go.Bar(x=NAMES, y=d[t], marker=dict(color=COL, cornerradius=10), width=.52, hovertemplate="%{x}: %{y:.2%}<extra></extra>", text=[f"{v:.0%}" for v in d[t]], textposition="outside")
    f = go.Figure(bar(0), frames=[go.Frame(data=[bar(t)], name=str(t), layout=dict(title_text=f"Day {t}")) for t in range(n + 1)])
    play = dict(label="Play", method="animate", args=[None, dict(frame=dict(duration=600), transition=dict(duration=400), fromcurrent=False)])
    f.update_layout(updatemenus=[dict(type="buttons", buttons=[play], x=1, xanchor="right", y=1.2, font=dict(color="#111"))])
    plot(style(f, 420, title="Day 0", yaxis_range=[0, 1.12], yaxis_tickformat=".0%", yaxis_title="Probability", xaxis_title="Weather state"))

    st.subheader("Forecasting Mathematics")
    vec = lambda v: r"\begin{bmatrix}" + " & ".join(f"{x:.4f}" for x in v) + r"\end{bmatrix}"
    mat = r"\begin{bmatrix}" + r" \\ ".join(" & ".join(f"{x:.4f}" for x in row) for row in P) + r"\end{bmatrix}"
    with st.container(border=True):
        st.markdown("**One-step forecasting**")
        st.latex(r"\pi(n+1)=\pi(n)\,P")
        st.markdown("**Multi-step forecasting**")
        st.latex(r"\pi(n)=\pi(0)\,P^{n}")
        st.markdown(f"""
- **π(n):** probability distribution after n steps (the current one when stepping to n+1), ordered as {", ".join(NAMES)}.
- **P:** transition matrix (row: today, column: tomorrow), written here as decimals.
- **π(0):** initial distribution: 1 for today's weather, 0 for the others.
- **n:** number of future days.
""")
    with st.container(border=True):
        st.markdown(f"**Numerical example: today is {NAMES[start]}**")
        st.latex(r"P=" + mat)
        st.latex(r"\pi(0)=" + vec(d[0]))
        st.latex(r"\pi(1)=\pi(0)\,P=" + vec(forecast(P, start, 1)[1]))
        two = forecast(P, start, 2)
        st.latex(r"\pi(2)=\pi(1)\,P=" + vec(two[2]))
        terms = " + ".join(f"({two[1][k]:.4f})({P[k, 0]:.4f})" for k in range(N))
        st.markdown(f"How the {NAMES[0]} value of π(2) is obtained:")
        st.latex(terms + rf" \approx {two[2][0]:.4f}")
        st.markdown(f"**Your selected horizon (n = {n})**, the same result shown in the cards above:")
        st.latex(rf"\pi({n})=\pi(0)\,P^{{{n}}}=" + vec(d[-1]))
        st.caption("Values are rounded to 4 decimals. The application applies the one-step formula n times, which is equivalent to π(0)Pⁿ.")

elif page == "Markov Visualization":
    html(head("Markov chain", "Markov Visualization", "The weather states, every transition between them, and the rule that links one day to the next."))
    st.subheader("Weather states")
    st.write("The chain is in exactly one state each day. Each card shows where it can go tomorrow.")
    for i, col in enumerate(st.columns(N)):
        rows = ""
        for j in range(N):
            own = i == j
            box = f"border:1px solid {COL[i]};background:rgba(255,255,255,.06)" if own else "border:1px dashed rgba(255,255,255,.14)"
            rows += (f'<div style="{box};border-radius:12px;padding:10px 12px;margin-top:10px">'
                     f'<div style="display:flex;justify-content:space-between;font-size:14px"><span>{NAMES[i]} → {NAMES[j]}</span><b>{pct(P[i, j])}</b></div>'
                     f'<div class="bar"><i style="width:{P[i, j] * 100:.1f}%;background:{COL[j]}"></i></div>'
                     f'<small style="color:#8B93A7">{"↻ Self-transition (stays)" if own else "Changes state"}</small></div>')
        col.markdown(H(f'<div class="glass"><h4>{LABEL[i]}</h4>{rows}</div>'), unsafe_allow_html=True)
    st.subheader("Transition graph")
    st.write("Arrow colour shows the starting state and dashed loops mean the state stays. Larger dots leave the current state.")
    now = today("viz")
    html('<div class="panel">' + network(P, now) + '</div>')
    st.subheader("First-order Markov property")
    with st.container(border=True):
        st.latex(r"P(X_{t+1}=j \mid X_t=i, X_{t-1},\dots,X_0)=P(X_{t+1}=j \mid X_t=i)")
        st.markdown("Once the current weather state is known, previous weather states do not provide additional information about tomorrow.")
    st.subheader("Does yesterday matter?")
    for col, past in zip(st.columns(2), ["Sunny → Sunny", "Rainy → Rainy"]):
        probs = ", ".join(f"{NAMES[k]} {P[now, k]:.0%}" for k in range(N))
        col.info(f"History: {past} → **{NAMES[now]}** today\n\nTomorrow: {probs}")
    st.write("Different histories, same forecast: only the current state counts.")

else:
    html(head("Monte Carlo", "Simulation", "Each day is drawn using only the previous day’s row of the matrix."))
    a, b, c = st.columns(3)
    with a:
        start = today("sim")
    days = b.slider("Days", 5, 100, 14)
    seed = c.number_input("Random seed (change for a new run)", 0, 9999, 1)
    paths = st.radio("Number of simulations", [100, 1000, 2000, 10000], index=2, horizontal=True, format_func=lambda v: f"{v:,}")
    sim = simulate(P, start, days, paths, seed)
    st.subheader("One possible future")
    if st.button("Replay"):
        st.session_state.run += 1
    html('<div class="strip">' + "".join(f'<div style="animation-name:tile{st.session_state.run % 2};animation-delay:{min(t, 40) * .25:.2f}s;border-color:{COL[k]};background:linear-gradient(180deg,{COL[k]}66,rgba(14,22,38,.55))">{ICON[k]}<small>Day {t}</small></div>' for t, k in enumerate(sim[0])) + '</div>')
    f = go.Figure()
    for k in range(N):
        f.add_scatter(y=(sim == k).mean(axis=0), name=NAMES[k], mode="lines", line=dict(color=COL[k], width=3, shape="spline", smoothing=.5), hovertemplate="%{y:.1%}")
    plot(style(f, 400, title=f"Share of {paths:,} simulations in each state", xaxis_title="Days ahead", yaxis_range=[0, 1], yaxis_tickformat=".0%", yaxis_title="Share", hovermode="x unified"))

    theory = forecast(P, start, days)[days]
    experiment = np.bincount(sim[:, days], minlength=N) / paths
    error = np.abs(experiment - theory)
    st.subheader(f"Theoretical vs experimental, day {days}")
    st.write(f"Both start from a {NAMES[start]} day and look exactly {days} days ahead. Simulations run: {paths:,}.")
    f = go.Figure()
    for label, values, shape in [("Theoretical π₀Pⁿ", theory, ""), ("Experimental (Monte Carlo)", experiment, "/")]:
        f.add_bar(name=label, x=NAMES, y=values, text=[f"{v:.2%}" for v in values], textposition="outside",
                  marker=dict(color=COL, pattern=dict(shape=shape, fgcolor="#0B1220", solidity=.25), cornerradius=8),
                  hovertemplate="%{x}: %{y:.2%}")
    plot(style(f, 420, barmode="group", yaxis_range=[0, 1.12], yaxis_tickformat=".0%", yaxis_title="Probability"))
    st.subheader("Simulation accuracy")
    rows = "".join(f'<tr><th>{LABEL[k]}</th><td>{theory[k]:.2%}</td><td>{experiment[k]:.2%}</td><td>{error[k] * 100:.2f} pts</td></tr>' for k in range(N))
    html('<div class="glass" style="overflow-x:auto"><table class="tbl"><tr><th>State</th><th>Theoretical</th><th>Experimental</th><th>Absolute error</th></tr>'
         f'{rows}<tr><th>Average</th><td></td><td></td><td><b>{error.mean() * 100:.2f} pts</b></td></tr></table></div>')
    st.caption("Error = |experimental − theoretical|, in percentage points (pts).")
    st.subheader("Why do the results get closer?")
    with st.container(border=True):
        st.markdown("Each simulation is one independent random future. By the **law of large numbers**, the share of runs ending in a state "
                    "approaches its theoretical probability p as the number of runs N grows. The typical random error is about:")
        st.latex(r"\sqrt{\dfrac{p(1-p)}{N}}")
        st.markdown("So 100 times more simulations gives about 10 times less typical error. A single run can still be lucky or unlucky, "
                    "so the error does not have to fall at every step.")
