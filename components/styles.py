"""Design system: CSS, HTML helpers and Plotly theme for WeatherChain."""
import re

PAL = ["#22D3EE", "#3B82F6", "#8B5CF6"]


def H(s):
    """Collapse HTML to one line so Markdown never treats it as a code block."""
    return re.sub(r"\n\s*", "", s).strip()


def rgba(hex_, a):
    h = hex_.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{a})"


CSS = """<style>
:root{--gl:rgba(10,18,32,.70);--ln:rgba(255,255,255,.18);--mut:rgba(235,242,255,.74)}
html,body{background:#0b1220}.stApp{background:transparent;color:#fff;font-family:"SF Pro Display","Segoe UI Variable","Segoe UI",system-ui,sans-serif}
.sky-layer{position:fixed;inset:0;z-index:-1;background-size:cover;background-position:center;pointer-events:none}
.sky-layer:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,12,20,.42),rgba(5,12,20,.60))}
.rain{position:fixed;inset:0;z-index:-1;pointer-events:none;background:repeating-linear-gradient(103deg,transparent 0 37px,rgba(200,220,255,.16) 37px 38px,transparent 38px 83px);mask:repeating-linear-gradient(180deg,#000 0 60px,transparent 60px 140px);-webkit-mask:repeating-linear-gradient(180deg,#000 0 60px,transparent 60px 140px);mask-size:100% 140px;-webkit-mask-size:100% 140px;animation:rain .45s linear infinite}
@keyframes rain{to{mask-position:-32px 140px;-webkit-mask-position:-32px 140px}}
header[data-testid="stHeader"]{background:transparent}[data-testid="stMainMenu"],.stAppDeployButton,[data-testid="stDecoration"],footer{display:none!important}
.block-container{max-width:1180px;padding:3rem 2.5rem 4rem;position:relative}
section[data-testid="stSidebar"]{background:rgba(8,14,26,.34);backdrop-filter:blur(28px);border-right:1px solid var(--ln)}
[data-testid="stSidebar"] [role="radiogroup"] label{width:100%;padding:11px 14px;border-radius:14px;border:1px solid transparent;transition:.3s;cursor:pointer}
[data-testid="stSidebar"] [role="radiogroup"] label>div:first-child{display:none}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:rgba(255,255,255,.09);transform:translateX(4px)}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:rgba(255,255,255,.17);border-color:var(--ln)}
[data-testid="stSidebar"] [role="radiogroup"] label:focus-within{outline:2px solid #fff}
.brand{display:flex;gap:12px;align-items:center;padding:4px 4px 20px}.brand b{font-size:18px;font-weight:600}.brand small{display:block;color:var(--mut)}.logo{font-size:28px}
.glass,.stPlotlyChart,[data-testid="stDataFrame"],.katex-display,div[data-testid="stVerticalBlockBorderWrapper"],.panel{background:var(--gl);border:1px solid var(--ln);border-radius:24px;backdrop-filter:blur(22px) saturate(130%);-webkit-backdrop-filter:blur(22px) saturate(130%);box-shadow:0 20px 50px rgba(0,0,0,.28),inset 0 1px 0 rgba(255,255,255,.1)}
.glass{padding:22px;height:100%;transition:transform .35s,border-color .35s;margin-bottom:12px}.glass:hover{transform:translateY(-5px);border-color:rgba(255,255,255,.45)}
.glass p{color:var(--mut)}.katex-display{padding:16px;overflow-x:auto}.stPlotlyChart,.panel{padding:10px;overflow:hidden}
h1,h2,h3{text-shadow:0 2px 18px rgba(0,0,0,.45);font-weight:500}.ph{margin-bottom:22px}.ph h1{font-size:46px;font-weight:300;padding:0}.sub{color:var(--mut);max-width:640px;font-size:16px}.eyebrow{display:none}
.hero{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:28px;padding:34px 4px 30px;text-shadow:0 2px 20px rgba(0,0,0,.55)}
.now .big{font-size:clamp(56px,9vw,116px);font-weight:200;line-height:1}.now .em{font-size:64px;display:inline-block;animation:float 5s ease-in-out infinite}@keyframes float{50%{transform:translateY(-12px)}}
.next{min-width:250px}.next b{display:block;font-size:64px;font-weight:200;line-height:1.1}
.kpi{text-align:center}.kpi .l{font-size:17px}.kpi .v{font-size:32px;font-weight:300}.kpi .s{font-size:13px;color:var(--mut)}
.gauge{position:relative;width:150px;height:150px;margin:10px auto}.gauge svg{transform:rotate(-90deg);filter:drop-shadow(0 0 8px rgba(255,255,255,.3))}.gauge .v{position:absolute;inset:0;display:grid;place-items:center}
.arc{animation:arc 1.4s cubic-bezier(.2,.8,.2,1)}@keyframes arc{from{stroke-dasharray:0 327}}
@property --i{syntax:"<integer>";inherits:false;initial-value:0}.count{counter-reset:i var(--i);animation:count 1.4s ease-out}.count:before{content:counter(i)}@keyframes count{from{--i:0}}
.bar{height:6px;border-radius:9px;background:rgba(255,255,255,.14);overflow:hidden;margin-top:6px}.bar i{display:block;height:100%;animation:grow 1.2s ease-out}@keyframes grow{from{width:0}}
.stack{display:flex;height:14px;border-radius:9px;overflow:hidden;margin:6px 0 16px;animation:grow 1.4s ease-out}.legend{display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px}
.tbl{width:100%;border-collapse:separate;border-spacing:6px;text-align:center}.tbl td,.tbl th{border:0!important;padding:14px 6px;border-radius:12px}
.strip{display:flex;gap:10px;overflow-x:auto;padding:16px}.strip div{flex:0 0 88px;text-align:center;font-size:36px;padding:16px 4px;border-radius:44px;border:1px solid var(--ln);animation-duration:.7s;animation-fill-mode:both}.strip small{display:block;font-size:12px}
@keyframes tile0{from{opacity:0;transform:translateY(24px) scale(.85)}}@keyframes tile1{from{opacity:0;transform:translateY(24px) scale(.85)}}
.net{width:100%;display:block;margin:auto}.net path{fill:none;filter:drop-shadow(0 0 5px rgba(255,255,255,.35))}.net text{fill:#fff;font-size:14px;font-weight:600;text-anchor:middle}.net text.ic{font-size:28px}
.ring{fill:none;stroke-width:2;transform-box:fill-box;transform-origin:center;animation:ring 2.2s ease-out infinite}@keyframes ring{to{transform:scale(1.5);opacity:0}}
.stButton button{border-radius:30px;background:var(--gl);border:1px solid var(--ln);backdrop-filter:blur(16px);color:#fff}
[data-baseweb="select"]>div,[data-testid="stNumberInput"] input{background:var(--gl)!important;border-radius:14px}
@media(max-width:768px){.block-container{padding:3.5rem 1rem}.ph h1{font-size:32px}section[data-testid="stSidebar"]{background:rgba(8,14,26,.88)}}
@media(min-width:769px){section[data-testid="stSidebar"]{margin:14px 0 14px 14px;height:calc(100vh - 28px);border:1px solid var(--ln);border-radius:32px}}
.tag{display:inline-block;padding:7px 16px;border-radius:30px;background:rgba(255,255,255,.14);border:1px solid var(--ln);backdrop-filter:blur(14px);font-size:13px}
.head{font-size:clamp(42px,5.6vw,76px);font-weight:300;line-height:1.08;margin:18px 0 14px;text-shadow:0 3px 24px rgba(0,0,0,.6)}
.side{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:16px 20px;margin-bottom:12px}.side small{display:block;color:var(--mut)}.side b{font-size:38px;font-weight:300}
.wave{overflow-x:auto;margin:22px 0}.wave svg{width:100%;min-width:620px;display:block}.wave text{fill:#fff;text-anchor:middle;font-size:15px}
.line{stroke-dasharray:1600;animation:line 2.4s ease-out}@keyframes line{from{stroke-dashoffset:1600}}
[data-testid="stSidebar"] [role="radiogroup"]{gap:8px}[data-testid="stSidebar"] [role="radiogroup"] label:before{content:"";width:22px;height:22px;flex:none;margin-right:12px;align-self:center;background:#e8f1ff;-webkit-mask-size:contain;mask-size:contain}
.logo{font-size:34px}
.st-key-matrix{background:var(--gl);border:1px solid var(--ln);border-radius:24px;padding:20px;backdrop-filter:blur(22px);overflow-x:auto}
.st-key-matrix [data-testid="stHorizontalBlock"]{flex-wrap:nowrap;min-width:600px;border-bottom:1px solid rgba(255,255,255,.12);padding:8px;border-radius:12px;transition:background .2s}
.st-key-matrix [data-testid="stHorizontalBlock"]:hover{background:rgba(255,255,255,.06)}.st-key-matrix [data-testid="stColumn"]{min-width:0!important}
.th{text-align:center;font-weight:600;font-size:14px}.rh{border-left:4px solid;padding:8px 12px;font-weight:600}
.st-key-matrix input{text-align:center;font-size:18px;font-variant-numeric:tabular-nums}.st-key-matrix [data-testid="stNumberInputContainer"]{border:1px solid rgba(255,255,255,.3);border-radius:12px}
.total{text-align:center;padding:9px;border-radius:12px;font-weight:600;border:1px solid}.total.ok{color:#86EFAC;background:rgba(34,197,94,.14)}.total.bad{color:#FCA5A5;background:rgba(239,68,68,.2)}
[data-testid="stAlert"]{background:rgba(10,18,32,.82);border-radius:14px}[data-testid="stCaptionContainer"]{color:#fff;text-shadow:0 1px 6px #000}
iframe[title*="weather_select"]{display:block;max-width:340px;color-scheme:normal;border-radius:24px;backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px)}
[data-testid="stElementContainer"]:has([data-testid="stMarkdownContainer"]>style:only-child),[data-testid="stElementContainer"]:has(.sky-layer){position:absolute;width:0;height:0}
.stMain,.block-container,[data-testid="stColumn"]{min-width:0}.stPlotlyChart,.panel,.glass{max-width:100%}
[data-testid="stSidebarContent"]{overflow-y:auto}[data-testid="stSidebarHeader"]{height:2.5rem;margin-bottom:0}
@media(min-width:769px){
section[data-testid="stSidebar"]{height:calc(100dvh - 28px)}
.block-container{width:calc(100% - 28px);max-width:1600px;min-height:calc(100dvh - 28px);margin:14px auto;padding:2.5rem clamp(1.25rem,2.5vw,3rem) 2.5rem;border:1px solid var(--ln);border-radius:32px;background:rgba(8,14,26,.22)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}.count{counter-reset:i var(--i)}}
</style>"""


def head(eyebrow, title, sub):
    return H(f'<div class="ph"><div class="eyebrow">{eyebrow}</div><h1>{title}</h1><div class="sub">{sub}</div></div>')


def kpi(label, value, sub="", pct=None, color="#fff"):
    whole, _, rest = value.partition(".")
    ring = (f'<div class="gauge"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="52" fill="none" stroke="rgba(255,255,255,.14)" stroke-width="6"/>'
            f'<circle class="arc" cx="60" cy="60" r="52" fill="none" stroke="{color}" stroke-width="7" stroke-linecap="round" stroke-dasharray="{326.7 * pct:.1f} 327"/></svg>'
            f'<div class="v"><span><span class="count" style="--i:{whole}"></span>.{rest}</span></div></div>')
    return H(f'<div class="glass kpi"><div class="l">{label}</div>{ring}<div class="s">{sub}</div></div>')


def style(f, h=380, **kw):
    f.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=h,
                    font=dict(family="Segoe UI, sans-serif", color="#E8EEFA"), margin=dict(l=8, r=8, t=56, b=8),
                    legend=dict(orientation="h", y=1.14, x=0), title_font=dict(size=15, color="#E6EAF5"),
                    hoverlabel=dict(bgcolor="#0B1020", bordercolor="#22D3EE", font_family="Segoe UI, sans-serif"), **kw)
    f.update_xaxes(gridcolor="rgba(255,255,255,.13)", zeroline=False, linecolor="rgba(255,255,255,.1)")
    f.update_yaxes(gridcolor="rgba(255,255,255,.13)", zeroline=False)
    return f
