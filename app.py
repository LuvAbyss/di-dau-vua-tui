"""Đi Đâu Vừa Túi – chạy: streamlit run app.py"""
import html
import math
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core import (MILK_TEA, MODE_COL, ORIGIN_COL, PHO, STYLES, cost_parts, load_cities, money, rank,
                  suggest_fix, trip_len, verdict)

# --- Cấu hình nhóm: để trống thì dòng tương ứng tự ẩn khỏi web ---
TEAM_NAME = ""       # ví dụ: "Vừa Túi Team"
MEMBERS = ""         # ví dụ: "Nguyễn Văn A, Trần Thị B, ..."
DATA_SOURCE = "Traveloka, Vexere, ĐSVN, Klook, Trip.com và cổng du lịch các tỉnh"
DATA_DATE = ""       # ví dụ: "05/12/2026"
COMMUNITY_CSV = Path(__file__).parent / "data" / "community.csv"  # góp ý của người dùng
HERO_DIR = Path(__file__).parent / "static" / "hero"  # bỏ ảnh .jpg/.png/.webp vào đây để làm ảnh nền hero

STYLE_DESC = {
    "Tiết kiệm": "×0.8 · Phương tiện phổ thông, homestay/hostel, ăn đồ địa phương",
    "Vừa phải": "×1.0 · Cân bằng trải nghiệm và chi phí, khách sạn 2–3 sao",
    "Thoải mái": "×1.4 · Ưu tiên tiện nghi, di chuyển nhanh, nghỉ dưỡng tốt",
}
VERDICT = {
    "green": ("🟢", "Rất vừa túi"),
    "yellow": ("🟡", "Sát túi"),
    "red": ("🔴", "Vượt túi"),
}
DONUT_COLORS = ["#2E4558", "#6889B2", "#B75F41", "#A9BCD6"]

st.set_page_config(page_title="Đi Đâu Vừa Túi", page_icon="🎒", layout="wide")

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');
:root{--navy:#2E4558;--blue:#6889B2;--bg:#F3F6FC;--accent:#B75F41;--muted:#4A5D72;--soft:#5B6B7D;--green:#2F9E6B;--yellow:#D99A1E;--red:#E0605A;}
html,body,[class*="st-"],.stMarkdown,button,input,h1,h2,h4{font-family:'Be Vietnam Pro',sans-serif;}
[data-testid="stIconMaterial"]{font-family:'Material Symbols Rounded'!important;}
header[data-testid="stHeader"],footer,#MainMenu{display:none;}
.block-container{max-width:1180px;padding-top:1rem;padding-bottom:0;}
html{scroll-behavior:smooth;}
a{color:var(--accent);}
[data-testid="stWidgetLabel"] p{color:var(--navy);font-weight:600;}
[data-testid="stCaptionContainer"],.stRadio [data-testid="stCaptionContainer"] p{color:var(--soft)!important;}
/* hero */
.hero{position:relative;overflow:hidden;min-height:100vh;width:100vw;margin:-1rem 0 0 calc(50% - 50vw);color:#fff;background:var(--navy);}
[data-testid="stMain"]{overflow-x:hidden;}
.hero .slides{position:absolute;inset:0;animation:kb 2.6s ease-out both;}
.hero .slide{position:absolute;inset:0;background-size:cover;background-position:center;}
.hero .shade{position:absolute;inset:0;background:linear-gradient(90deg,rgba(20,32,44,.82) 0%,rgba(30,46,60,.5) 55%,rgba(30,46,60,.15) 100%),linear-gradient(0deg,rgba(20,32,44,.55) 0%,transparent 35%);}
.hero .inner{position:relative;max-width:1180px;min-height:100vh;margin:0 auto;padding:28px 44px 120px;display:flex;flex-direction:column;}
.hero .body{margin:auto 0;}
.nav{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;}
.logo{font-weight:800;letter-spacing:.08em;font-size:1.05rem;color:#fff;}
.logo span{color:#F2B59E;}
.nav a{color:#fff;text-decoration:none;font-size:.92rem;margin-left:26px;opacity:.9;}
.nav a:hover{opacity:1;text-decoration:underline;}
.hero h1{font-size:clamp(2.4rem,5.4vw,4.4rem);line-height:1.08;font-weight:800;margin:0 0 18px;max-width:660px;color:#fff;text-shadow:0 2px 18px rgba(0,0,0,.25);}
.hero p{font-size:1.1rem;max-width:540px;line-height:1.6;}
.cta{display:inline-block;margin-top:26px;background:var(--accent);color:#fff!important;padding:15px 30px;border-radius:999px;font-weight:700;text-decoration:none;box-shadow:0 10px 24px rgba(183,95,65,.4);}
.cta:hover{filter:brightness(1.08);}
.features{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin:-80px 28px 0;position:relative;}
.feat{background:#fff;border-radius:20px;padding:22px;box-shadow:0 14px 34px rgba(46,69,88,.12);}
.feat .ic{width:42px;height:42px;border-radius:12px;background:var(--bg);display:grid;place-items:center;font-size:1.3rem;margin-bottom:12px;}
.feat b{display:block;color:var(--navy);margin-bottom:6px;font-size:1.05rem;}
.feat span{color:var(--muted);font-size:.93rem;line-height:1.55;}
@media(max-width:760px){.features{grid-template-columns:1fr;margin:16px 0 0}.nav a{margin:0 14px 0 0}.hero .inner{padding:24px}}
/* animation: khởi động, cuộn trang, nhảy tới mục */
@keyframes up{from{opacity:0;transform:translateY(28px)}to{opacity:1;transform:none}}
@keyframes kb{from{transform:scale(1.12);opacity:.3}to{transform:scale(1);opacity:1}}
@keyframes flash{0%,40%{color:var(--accent)}100%{color:var(--navy)}}
.hero .nav{animation:up .8s ease both;}
.hero h1{animation:up .9s .2s ease both;} .hero p{animation:up .9s .35s ease both;} .cta{animation:up .9s .5s ease both;}
.feat{animation:up .8s ease both;} .feat:nth-child(1){animation-delay:.7s} .feat:nth-child(2){animation-delay:.85s} .feat:nth-child(3){animation-delay:1s}
@supports (animation-timeline:view()){
.sec-head,.st-key-formcard,.plan,[class*="st-key-rk_"],.ticket,.metric,.bd,.att,.fixbox,.formula,.cm-card,.foot{animation:up linear both;animation-timeline:view();animation-range:entry 0% entry 70%;}
}
.sec-head{scroll-margin-top:24px;} .sec-head:target h2{animation:flash 1.6s ease;}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
/* sections */
.sec-head{margin:70px 0 18px;}
.sec-head .kicker{color:var(--accent);font-weight:700;letter-spacing:.14em;font-size:.78rem;text-transform:uppercase;}
.sec-head h2{color:var(--navy);font-size:2rem;font-weight:800;margin:6px 0 8px;padding:0;}
.sec-head p{color:var(--muted);max-width:720px;margin:0;}
.stButton > button{border-radius:999px;}
.stButton > button[kind="primary"]{padding:.7rem 1.6rem;font-weight:700;}
/* form */
.st-key-formcard{background:#fff;border-radius:24px;padding:26px 28px;box-shadow:0 12px 32px rgba(46,69,88,.08);}
.st-key-style div[role="radiogroup"],.st-key-origin div[role="radiogroup"]{display:grid;gap:12px;}
.st-key-style div[role="radiogroup"]{grid-template-columns:repeat(3,1fr);}
.st-key-origin div[role="radiogroup"]{grid-template-columns:repeat(2,1fr);}
.st-key-style div[role="radiogroup"] > div,.st-key-origin div[role="radiogroup"] > div{margin:0;cursor:pointer;border:1.5px solid #D8E1EE;border-radius:16px;padding:12px 14px;background:#FAFBFE;align-items:flex-start;transition:.15s;}
.st-key-style div[role="radiogroup"] > div:has(input:checked),.st-key-origin div[role="radiogroup"] > div:has(input:checked){border-color:var(--accent);background:#FBEFEA;box-shadow:0 6px 16px rgba(183,95,65,.15);}
.st-key-style [data-testid="stRadioOption"] p{font-weight:700;color:var(--navy);}
@media(max-width:760px){.st-key-style div[role="radiogroup"]{grid-template-columns:1fr}}
.plan{background:linear-gradient(160deg,#2E4558 0%,#3E5B75 100%);color:#fff;border-radius:24px;padding:26px 26px 22px;box-shadow:0 16px 36px rgba(46,69,88,.25);}
.plan .k{font-size:.75rem;letter-spacing:.18em;font-weight:700;color:#F2B59E;}
.plan .big{font-family:'JetBrains Mono',monospace;font-size:1.9rem;font-weight:700;margin:10px 0 2px;}
.plan .sub{color:#C9D4E5;font-size:.88rem;margin-bottom:16px;}
.plan .row{display:flex;justify-content:space-between;padding:10px 0;border-top:1px dashed rgba(255,255,255,.22);font-size:.95rem;}
.plan .row span{color:#C9D4E5;} .plan .row b{color:#fff;}
.st-key-go,.st-key-go .stButton,.st-key-go button{width:100%!important;}
.st-key-go button{margin-top:14px;padding:.85rem 1rem;font-size:1.02rem;}
/* bảng xếp hạng: mỗi dòng là 1 nút trong suốt phủ lên thẻ */
.rgrid{display:grid;grid-template-columns:64px 1.8fr 1.1fr 1.2fr 1.2fr 1.1fr;align-items:center;gap:8px;padding:0 18px;}
.rhead{font-size:.78rem;text-transform:uppercase;letter-spacing:.08em;color:var(--soft);font-weight:700;}
.rrow{background:#fff;border-radius:16px;padding-top:14px;padding-bottom:14px;color:var(--navy);border:1.5px solid transparent;transition:.15s;}
.rrow .rk{font-family:'JetBrains Mono',monospace;font-weight:700;color:var(--blue);}
.rrow .city{font-weight:700;display:flex;align-items:center;gap:12px;}
.rrow .thumb{width:58px;height:42px;border-radius:10px;object-fit:cover;flex:none;} .rrow .num{font-family:'JetBrains Mono',monospace;}
.rrow .go{color:var(--accent);font-weight:700;font-size:.85rem;opacity:0;transition:.15s;}
.rrow.sel{border-color:var(--accent);background:#FBEFEA;}
.st-key-ranklist{gap:8px;}
[class*="st-key-rk_"]{position:relative;gap:0;}
[class*="st-key-rk_"]:hover .rrow{box-shadow:0 10px 24px rgba(46,69,88,.12);transform:translateY(-1px);}
[class*="st-key-rk_"]:hover .rrow .go{opacity:1;}
[class*="st-key-pick_"]{position:absolute!important;inset:0;z-index:2;width:100%!important;height:100%!important;}
[class*="st-key-pick_"] .stButton,[class*="st-key-pick_"] button{width:100%!important;height:100%!important;opacity:0;cursor:pointer;}
[class*="st-key-rk_"]:has(button:focus-visible) .rrow{outline:3px solid var(--blue);}
@media(max-width:760px){.rgrid{grid-template-columns:44px 1.6fr 1.2fr 1fr}.rgrid .hide-m{display:none}}
.pos{color:var(--green);} .neg{color:var(--red);}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:.82rem;font-weight:600;}
.b-green{background:#E3F4EC;color:#1F7A52;} .b-yellow{background:#FBF0DA;color:#8A5E08;} .b-red{background:#FBE5E4;color:#B23B35;}
.hint{color:var(--muted);font-size:.95rem;margin:6px 0 4px;}
/* vé */
.ticket{display:flex;background:#fff;border-radius:22px;box-shadow:0 14px 34px rgba(46,69,88,.12);overflow:hidden;}
.t-photo{width:210px;background-size:cover;background-position:center;flex:none;}
.t-main{flex:1;padding:26px 30px;}
.t-stub{width:140px;padding:26px 18px;border-left:2px dashed #C9D4E5;position:relative;background:#FBFCFE;display:flex;flex-direction:column;justify-content:space-between;}
.t-stub:before,.t-stub:after{content:"";position:absolute;left:-13px;width:24px;height:24px;border-radius:50%;background:var(--bg);}
.t-stub:before{top:-12px;} .t-stub:after{bottom:-12px;}
.t-top{font-size:.75rem;letter-spacing:.2em;font-weight:700;color:var(--accent);}
.t-route{display:flex;align-items:center;gap:18px;margin:14px 0 6px;}
.t-route small{display:block;font-size:.7rem;color:var(--soft);letter-spacing:.12em;}
.t-route b{font-family:'JetBrains Mono',monospace;font-size:1.45rem;color:var(--navy);white-space:nowrap;}
.t-route .plane{flex:1;border-top:2px dashed #C9D4E5;position:relative;height:0;}
.t-route .plane span{position:absolute;left:50%;top:-15px;transform:translateX(-50%);background:#fff;padding:0 8px;color:var(--accent);font-size:1.2rem;}
.t-info{color:var(--muted);font-size:.92rem;margin-bottom:6px;}
.t-mode{display:inline-block;background:var(--bg);color:var(--navy);border-radius:999px;padding:4px 12px;font-size:.85rem;font-weight:600;margin-bottom:16px;}
.t-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px 24px;border-top:1px solid #E6ECF5;padding-top:16px;}
.t-grid small{display:block;font-size:.72rem;text-transform:uppercase;letter-spacing:.1em;color:var(--soft);}
.t-grid b{font-family:'JetBrains Mono',monospace;color:var(--navy);font-size:1.05rem;}
.t-grid em{display:block;font-style:normal;color:var(--soft);font-size:.8rem;}
.t-foot{margin-top:18px;font-weight:700;color:var(--navy);font-size:.9rem;}
.barcode{height:56px;background:repeating-linear-gradient(90deg,var(--navy) 0 2px,transparent 2px 4px,var(--navy) 4px 7px,transparent 7px 9px,var(--navy) 9px 10px,transparent 10px 13px);opacity:.85;border-radius:4px;}
.t-stub .mono{font-family:'JetBrains Mono',monospace;color:var(--navy);font-size:.85rem;line-height:1.7;}
@media(max-width:1000px){.t-photo{width:120px}}
@media(max-width:760px){.ticket{flex-direction:column}.t-photo{width:auto;height:170px}.t-stub{width:auto;border-left:none;border-top:2px dashed #C9D4E5}.t-stub:before,.t-stub:after{display:none}}
.metric{background:#fff;border-radius:18px;padding:18px 20px;box-shadow:0 8px 24px rgba(46,69,88,.08);height:100%;}
.metric small{color:var(--soft);font-size:.78rem;text-transform:uppercase;letter-spacing:.08em;}
.metric b{display:block;font-family:'JetBrains Mono',monospace;font-size:1.35rem;color:var(--navy);margin:6px 0 2px;}
.metric span{color:var(--navy);font-size:.98rem;font-weight:600;}
.status{border-radius:16px;padding:16px 20px;font-weight:500;margin:16px 0;}
.s-green{background:#E3F4EC;color:#1F6E4A;border-left:5px solid var(--green);}
.s-yellow{background:#FBF0DA;color:#7A5206;border-left:5px solid var(--yellow);}
.s-red{background:#FBE5E4;color:#8F2925;border-left:5px solid var(--red);}
.fixbox{background:#fff;border-radius:20px;padding:22px 26px;border:2px solid #F2D3C7;margin-top:8px;}
.fixbox h4{color:var(--accent);margin:0 0 6px;padding:0;font-size:1.2rem;}
.fixbox p,.fixbox ol{color:var(--muted);}
.fixbox .tip{background:var(--bg);border-radius:12px;padding:12px 16px;color:var(--navy);font-weight:600;}
.bd{width:100%;border-collapse:separate;border-spacing:0;background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 8px 24px rgba(46,69,88,.08);margin-top:18px;}
.bd th{background:var(--navy);color:#fff;text-align:left;font-size:.8rem;letter-spacing:.06em;text-transform:uppercase;padding:12px 18px;}
.bd td{padding:13px 18px;border-top:1px solid #E6ECF5;color:var(--navy);vertical-align:top;}
.bd td small{display:block;color:var(--soft);font-size:.82rem;}
.bd .n{font-family:'JetBrains Mono',monospace;text-align:right;white-space:nowrap;font-weight:700;}
.bd tr.tot td{background:var(--bg);font-weight:800;}
.src{color:var(--soft);font-size:.82rem;margin-top:8px;word-break:break-word;}
.atts{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;}
.att{background:#fff;border-radius:18px;padding:18px 20px;box-shadow:0 8px 24px rgba(46,69,88,.08);}
.att .top{display:flex;justify-content:space-between;gap:12px;align-items:flex-start;}
.att b{color:var(--navy);font-size:1.02rem;}
.att .price{font-family:'JetBrains Mono',monospace;font-weight:700;color:var(--accent);white-space:nowrap;}
.att .cat{display:inline-block;background:var(--bg);color:var(--navy);border-radius:999px;padding:2px 10px;font-size:.78rem;font-weight:600;margin:6px 0;}
.att p{color:var(--muted);font-size:.86rem;margin:4px 0 10px;line-height:1.5;}
.att a{font-weight:600;font-size:.88rem;margin-right:16px;text-decoration:none;}
@media(max-width:760px){.atts{grid-template-columns:1fr}}
/* cách tính */
.formula{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;}
.formula div{background:var(--bg);border-radius:16px;padding:16px 20px;color:var(--navy);}
.formula b{display:block;color:var(--accent);margin-bottom:4px;}
.formula code{background:none;color:var(--muted);font-family:'JetBrains Mono',monospace;font-size:.86rem;padding:0;white-space:normal;}
@media(max-width:760px){.formula{grid-template-columns:1fr}}
.note{color:var(--muted);font-size:.9rem;margin-top:14px;}
.cm-card{background:#fff;border-radius:16px;padding:16px 20px;box-shadow:0 6px 18px rgba(46,69,88,.06);margin-bottom:12px;}
/* footer */
.foot{margin:80px -1rem 0;background:var(--navy);color:#DDE5F0;padding:48px 44px 30px;border-radius:28px 28px 0 0;}
.foot .logo{margin-bottom:12px;}
.foot .slogan{font-size:1.6rem;font-weight:800;color:#fff;margin:4px 0 18px;}
.foot p{max-width:720px;line-height:1.6;font-size:.95rem;}
.foot .dis{border-top:1px solid rgba(255,255,255,.18);margin-top:24px;padding-top:16px;font-size:.85rem;}
</style>
""")

df = load_cities()
atts = pd.read_csv("data/attractions.csv")
ss = st.session_state
ss.setdefault("searched", False)
ss.setdefault("show_fix", False)
ss.setdefault("style", "Vừa phải")
ss.setdefault("days", 3)
ss.setdefault("city", None)


def section(anchor, kicker, title, desc=""):
    st.html(f'<div class="sec-head" id="{anchor}"><div class="kicker">{kicker}</div>'
            f'<h2>{title}</h2><p>{desc}</p></div>')


# ---------- Section 1: Header & Hero ----------
HERO_ART = """
<svg viewBox="0 0 1200 540" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6889B2"/><stop offset=".7" stop-color="#E8B9A0"/><stop offset="1" stop-color="#F3D9C4"/></linearGradient>
<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4F7299"/><stop offset="1" stop-color="#2E4558"/></linearGradient></defs>
<rect width="1200" height="540" fill="url(#sky)"/>
<circle cx="930" cy="250" r="70" fill="#F6D7B0" opacity=".9"/>
<path d="M0 360 L140 250 L250 320 L390 190 L520 300 L640 230 L780 330 L900 210 L1040 300 L1200 230 L1200 540 L0 540Z" fill="#8FA6C4" opacity=".7"/>
<path d="M0 400 L180 300 L300 370 L460 280 L600 380 L760 300 L880 360 L1010 290 L1200 370 L1200 540 L0 540Z" fill="#5E7A9C"/>
<rect y="420" width="1200" height="120" fill="url(#sea)"/>
</svg>"""

photos = sorted(p.name for p in HERO_DIR.glob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}) \
    if HERO_DIR.exists() else []
if photos:
    # nhiều ảnh thì tự chuyển cảnh, mỗi ảnh 6 giây
    n, step = len(photos), 6
    pct = 100 / n
    css = "".join(f'.hero .slide:nth-child({i + 1}){{background-image:url("app/static/hero/{quote(f)}");'
                  f'animation-delay:{i * step}s;}}' for i, f in enumerate(photos))
    if n > 1:
        css += (f".hero .slide{{opacity:0;animation:heroFade {n * step}s infinite;}}"
                f"@keyframes heroFade{{0%{{opacity:0}}{pct * .15:.2f}%{{opacity:1}}{pct:.2f}%{{opacity:1}}"
                f"{pct * 1.15:.2f}%{{opacity:0}}100%{{opacity:0}}}}")
    slides = '<div class="slide"></div>' * n
else:
    css = f'.hero .slide{{background-image:url("data:image/svg+xml,{quote(HERO_ART.strip())}");}}'
    slides = '<div class="slide"></div>'
st.html(f"<style>{css}</style>")

st.html(f"""
<div class="hero"><div class="slides">{slides}</div><div class="shade"></div>
<div class="inner">
<div class="nav"><div class="logo">ĐI ĐÂU <span>VỪA TÚI</span></div>
<div><a href="#lap-du-toan">Ước tính ngân sách</a><a href="#xep-hang">Xếp hạng điểm đến</a><a href="#cach-tinh">Cách tính chi phí</a><a href="#cong-dong">Góp ý</a><a href="#ve-nhom">Về nhóm</a></div></div>
<div class="body">
<h1>Lên kèo vi vu – Không lo cháy túi.</h1>
<p>Lên kèo đi chơi thôi, còn đi đâu để tụi mình lo! Nhập ngân sách và số ngày nghỉ, Đi Đâu Vừa Túi sẽ gợi ý những tọa độ vi vu khắp Việt Nam mà ví tiền vẫn chill.</p>
<a class="cta" href="#lap-du-toan">Khám phá ngay →</a>
</div></div></div>
<div class="features">
<div class="feat"><div class="ic">💸</div><b>Có bao nhiêu, đi bấy nhiêu</b><span>Chưa biết đi đâu cũng chẳng sao! Nhập ngân sách, Đi Đâu Vừa Túi sẽ chọn lọc và xếp hạng các điểm đến khắp Việt Nam phù hợp với bạn.</span></div>
<div class="feat"><div class="ic">⚖️</div><b>Cân ví trước khi xách balo</b><span>Biết trước chuyến đi tốn khoảng bao nhiêu, còn dư hay cần thêm bao nhiêu để khỏi lo hụt ví.</span></div>
<div class="feat"><div class="ic">🛠️</div><b>Chỉnh nhẹ một chút, chuyến đi vẫn vui</b><span>Ngân sách chưa đủ? Đừng vội bỏ cuộc! Tụi mình sẽ gợi ý cách điều chỉnh kế hoạch để chuyến đi vừa vặn hơn với túi tiền.</span></div>
</div>
""")

# ---------- Section 2: Thiết lập chuyến đi ----------
section("lap-du-toan", "Bước 1", "1. Cho tụi mình biết túi tiền của bạn",
        "Nhập ngân sách cho cả nhóm, phần còn lại để tụi mình lo.")
form_col, plan_col = st.columns([1.7, 1], gap="large")
with form_col, st.container(key="formcard"):
    c1, c2 = st.columns([1.4, 1])
    budget = c1.number_input("💰 Ngân sách tối đa cho cả nhóm (VNĐ)", min_value=0, step=500_000, value=None,
                             placeholder="Ví dụ: 5.000.000", key="budget")
    people = c2.number_input("👥 Số người", min_value=1, max_value=30, value=1, step=1, key="people")
    origin = st.radio("📍 Điểm xuất phát", ["Hà Nội", "TP.HCM"], horizontal=True, key="origin")
    days = st.slider("📅 Số ngày", 1, 14, key="days")
    style = st.radio("🎒 Phong cách chi tiêu", list(STYLES), key="style", captions=list(STYLE_DESC.values()))
with plan_col:
    st.html(f"""<div class="plan"><div class="k">KẾ HOẠCH CỦA BẠN</div>
<div class="big">{money(budget) + ' đ' if budget else 'Chưa nhập'}</div>
<div class="sub">{'≈ ' + money(budget / people / days) + ' đ/người/ngày' if budget else 'Nhập ngân sách ở bên trái nhé'}</div>
<div class="row"><span>Xuất phát</span><b>{origin}</b></div>
<div class="row"><span>Thời gian</span><b>{trip_len(days)}</b></div>
<div class="row"><span>Số người</span><b>{people} người</b></div>
<div class="row"><span>Phong cách</span><b>{style} (×{STYLES[style]})</b></div>
</div>""")
    if st.button("Tìm điểm đến vừa túi →", type="primary", key="go"):
        ss.searched = True
        ss.show_fix = False

if ss.searched and not budget:
    st.warning("Bạn chưa nhập ngân sách kìa, cho tụi mình một con số nhé!")

# ---------- Section 3: Bảng xếp hạng ----------
ready = ss.searched and budget
section("xep-hang", "Bước 2",
        f"2. Với {money(budget)} VNĐ, bạn đi đâu được?" if ready else "Khám phá những điểm đến vừa túi tiền",
        f"So sánh chi phí tại {len(df)} điểm đến dựa trên kế hoạch của bạn, từ tiết kiệm nhất đến đắt nhất.")


def pick(c):
    ss.city = c
    ss.show_fix = False


if not ready:
    st.html('<p class="hint">👆 Nhập ngân sách rồi bấm <b>Tìm điểm đến vừa túi</b> để xem bảng xếp hạng.</p>')
else:
    ranked = rank(df, budget, origin, days, people, style)
    if ranked["total"].min() > budget:
        st.warning("Hình như ngân sách đang hơi khó chiều một chút! Bấm Sửa giúp tui để tụi mình tìm cách "
                   "điều chỉnh chuyến đi cho hợp ví hơn nha.")
    st.html('<p class="hint">👇 Bấm vào một điểm đến để xem <b>Vé du lịch</b>, chi tiết chi phí và chỗ vui chơi.</p>')
    img = dict(zip(df["city"], df["image"]))
    st.html('<div class="rgrid rhead"><div>Hạng</div><div>Điểm đến</div><div class="hide-m">Vùng miền</div>'
            '<div class="hide-m">Tổng chi phí (VNĐ)</div><div>Còn dư/thiếu</div><div>Đánh giá</div></div>')
    with st.container(key="ranklist"):
        for i, r in ranked.iterrows():
            icon, label = VERDICT[r["verdict"]]
            sign, cls = ("+", "pos") if r["diff"] >= 0 else ("−", "neg")
            with st.container(key=f"rk_{i}"):
                st.html(f'<div class="rgrid rrow {"sel" if r["city"] == ss.city else ""}">'
                        f'<div class="rk">#{i + 1}</div><div class="city"><img class="thumb" src="{img[r["city"]]}" alt="" loading="lazy">'
                        f'<span>{r["city"]} <span class="go">Xem vé →</span></span></div>'
                        f'<div class="hide-m">{r["region"]}</div><div class="num hide-m">{money(r["total"])}</div>'
                        f'<div class="num {cls}">{sign}{money(abs(r["diff"]))}</div>'
                        f'<div><span class="badge b-{r["verdict"]}">{icon} {label}</span></div></div>')
                st.button(f"Xem vé {r['city']}", key=f"pick_{i}", on_click=pick, args=(r["city"],))

    # ---------- Section 4: Vé du lịch ----------
    city = ss.city
    if city:
        row = df[df["city"] == city].iloc[0]
        parts = cost_parts(row, origin, days, people, style)
        total = sum(parts.values())
        diff = budget - total
        v = verdict(diff, budget)
        sign = "+" if diff >= 0 else "−"
        teas = abs(diff) / MILK_TEA
        phos = abs(diff) / PHO
        mode = row[MODE_COL[origin]]

        section("ve", "Bước 3", "Vé du lịch của bạn")
        left, right = st.columns([1.9, 1])
        with left:
            st.html(f"""
<div class="ticket"><div class="t-photo" style="background-image:url('{row["image"]}')"></div><div class="t-main">
<div class="t-top">CHUYẾN ĐI CỦA BẠN</div>
<div class="t-route"><div><small>TỪ</small><b>{origin.upper()}</b></div><div class="plane"><span>✈</span></div><div><small>ĐẾN</small><b>{city.upper()}</b></div></div>
<div class="t-info">{trip_len(days)} | {people} người | Phong cách {style}</div>
<div class="t-mode">🚍 Di chuyển: {mode} (khứ hồi)</div>
<div class="t-grid">
<div><small>Tổng chi phí</small><b>{money(total)} VNĐ</b></div>
<div><small>Bình quân</small><b>{money(total / people)} VNĐ/người</b><em>≈ {money(total / people / days)} VNĐ/người/ngày</em></div>
<div><small>Ngân sách</small><b>{money(budget)} VNĐ</b></div>
<div><small>Còn dư/thiếu</small><b class="{'pos' if diff >= 0 else 'neg'}">{sign}{money(abs(diff))} VNĐ</b><em>≈ {teas:.0f} ly trà sữa · {phos:.0f} bát phở</em></div>
</div>
<div class="t-foot">Đi Đâu Vừa Túi – Lên kèo vi vu, không lo cháy túi!</div>
</div>
<div class="t-stub"><div class="mono">{origin[:3].upper()} → {city[:3].upper()}<br>{trip_len(days) if days > 1 else '1N'} · {people}P<br>{style.upper()}</div><div class="barcode"></div></div></div>
""")
        with right:
            fig = go.Figure(go.Pie(labels=list(parts), values=list(parts.values()), hole=.62,
                                   marker=dict(colors=DONUT_COLORS, line=dict(color="#fff", width=3)),
                                   sort=False, textinfo="percent",
                                   hovertemplate="%{label}: %{value:,.0f} VNĐ<extra></extra>"))
            fig.update_layout(height=320, margin=dict(t=30, b=10, l=10, r=10), paper_bgcolor="rgba(0,0,0,0)",
                              font=dict(family="Be Vietnam Pro", color="#2E4558"),
                              title=dict(text="Phân bổ chi phí", x=.5, font=dict(size=15)),
                              legend=dict(orientation="h", y=-.08, x=.5, xanchor="center"),
                              separators=",.",
                              annotations=[dict(text=f"<b>{money(total)}</b><br>VNĐ", showarrow=False,
                                                font=dict(size=14, family="JetBrains Mono"))])
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

        m1, m2, m3 = st.columns(3)
        m1.html(f'<div class="metric"><small>Tổng chi phí dự kiến</small><b>{money(total)} VNĐ</b>'
                f'<span>đã tính cho {people} người, {trip_len(days)}</span></div>')
        m2.html(f'<div class="metric"><small>Bình quân mỗi người / ngày</small><b>{money(total / people / days)} VNĐ</b>'
                f'<span>≈ {money(total / people)} VNĐ/người cho cả chuyến</span></div>')
        m3.html(f'<div class="metric"><small>Chênh lệch ngân sách</small>'
                f'<b class="{"pos" if diff >= 0 else "neg"}">{sign}{money(abs(diff))} VNĐ</b>'
                f'<span>≈ {teas:.0f} ly trà sữa 🧋</span></div>')

        msg = {
            "green": f"Chuyến này nằm gọn trong tầm tay! Bạn còn dư {money(diff)} VNĐ, đủ để dự phòng phát sinh hoặc nâng lên mức Thoải mái.",
            "yellow": f"Vừa khít ngân sách! Còn dư {money(diff)} VNĐ, hãy canh kỹ khoản ăn uống và mua sắm nhé.",
            "red": f"Ví đang khóc rồi 🥲 Bạn thiếu {money(-diff)} VNĐ. Thử bấm Sửa giúp tui để tụi mình tìm cách cứu nhé.",
        }[v]
        st.html(f'<div class="status s-{v}">{VERDICT[v][0]} {msg}</div>')

        # ---------- Section 5: Sửa giúp tui ----------
        if diff < 0:
            if st.button("🛠️ Sửa giúp tui", type="primary"):
                ss.show_fix = True
            if ss.show_fix:
                fix = suggest_fix(df, city, budget, origin, days, people, style)
                tip = fix[0] if fix else ("Tụi mình đã thử hết rồi mà vẫn chưa đủ 😅 Bạn thử tăng ngân sách "
                                          "một chút hoặc giảm số người nhé.")
                st.html(f"""<div class="fixbox"><h4>Thiếu {money(-diff)} VNĐ? Để tụi mình thử giúp.</h4>
<p style="margin:0">Tụi mình thử lần lượt vài cách điều chỉnh nhỏ và chọn cách đầu tiên đủ để vừa túi:</p>
<ol><li>Giảm phong cách chi tiêu xuống một bậc</li><li>Bớt 1 ngày</li><li>Chuyển sang điểm đến rẻ nhất trong bảng xếp hạng</li></ol>
<div class="tip">💡 {tip}</div></div>""")

                def apply_fix(changes):
                    ss.update(changes)
                    ss.show_fix = False

                b1, b2, _ = st.columns([1, 1, 2])
                if fix:
                    b1.button("Áp dụng gợi ý này", type="primary", on_click=apply_fix, args=(fix[1],))
                b2.button("Giữ nguyên kế hoạch", on_click=lambda: ss.update(show_fix=False))

        # ---------- Chi tiết từng khoản ----------
        k = STYLES[style]
        nights, rooms = max(days - 1, 0), math.ceil(people / 2)
        lines = [
            ("🚍 Di chuyển", f"{mode} · khứ hồi", f"{money(row[ORIGIN_COL[origin]])} × {people} người", parts["Di chuyển"]),
            ("🏨 Lưu trú", f"{nights} đêm · {rooms} phòng", f"{money(row['lodging_per_night'])} × {nights} đêm × {rooms} phòng", parts["Lưu trú"]),
            ("🍜 Ăn uống", f"{days} ngày", f"{money(row['food_per_day'])} × {days} ngày × {people} người", parts["Ăn uống"]),
            ("🎡 Vui chơi", f"{days} ngày", f"{money(row['activity_per_day'])} × {days} ngày × {people} người", parts["Vui chơi"]),
        ]
        body = "".join(f"<tr><td><b>{a}</b><small>{b}</small></td><td>{c} × {k}</td><td class='n'>{money(v)}</td></tr>"
                       for a, b, c, v in lines)
        st.html(f"""<table class="bd"><tr><th>Khoản chi</th><th>Cách tính (× hệ số {style})</th><th style="text-align:right">VNĐ</th></tr>
{body}<tr class="tot"><td>Tổng cộng</td><td></td><td class="n">{money(total)}</td></tr></table>
<div class="src">Nguồn số liệu {city}: {html.escape(row["source_note"])}</div>""")

        # ---------- Địa điểm vui chơi ----------
        section("vui-choi", "Đến nơi rồi chơi gì?", f"Địa điểm vui chơi ở {city}",
                "Giá vé tham khảo cho 1 người lớn. Bấm để mở Google Maps hoặc xem ảnh.")
        cards = ""
        for _, a in atts[atts["city"] == city].iterrows():
            q = quote(f"{a['place']}, {city}")
            price = "Miễn phí" if a["ticket_price"] == 0 else f"{money(a['ticket_price'])}đ"
            note = a["source_note"] if isinstance(a["source_note"], str) else ""
            cards += (f'<div class="att"><div class="top"><b>{html.escape(a["place"])}</b><span class="price">{price}</span></div>'
                      f'<span class="cat">{html.escape(a["category"])}</span><p>{html.escape(note)}</p>'
                      f'<a href="https://www.google.com/maps/search/?api=1&query={q}" target="_blank">📍 Google Maps</a>'
                      f'<a href="https://www.google.com/search?tbm=isch&q={q}" target="_blank">🖼️ Xem ảnh</a></div>')
        st.html(f'<div class="atts">{cards}</div>' if cards else '<p class="hint">Chưa có dữ liệu địa điểm cho thành phố này.</p>')

# ---------- Section 6: Cách tính chi phí ----------
section("cach-tinh", "Minh bạch", "Chi phí được tính như thế nào?",
        "Khám phá cách tụi mình ước tính từng khoản chi phí cho chuyến đi của bạn.")
with st.expander("Xem công thức chi tiết"):
    source = f" do nhóm tự tổng hợp từ {DATA_SOURCE}" if DATA_SOURCE else " do nhóm tự tổng hợp"
    date = f" vào ngày {DATA_DATE}" if DATA_DATE else ""
    st.html(f"""<div class="formula">
<div><b>🚍 Di chuyển</b><code>giá vé khứ hồi mỗi người × số người (máy bay, xe khách hoặc limousine tùy tuyến)</code></div>
<div><b>🏨 Lưu trú</b><code>giá phòng mỗi đêm × số đêm × số phòng (2 người/phòng, làm tròn lên)</code></div>
<div><b>🍜 Ăn uống</b><code>chi phí ăn mỗi ngày × số ngày × số người</code></div>
<div><b>🎡 Vui chơi</b><code>chi phí vui chơi mỗi ngày × số ngày × số người</code></div>
<div><b>🧮 Tổng chi phí</b><code>(4 khoản trên) × hệ số phong cách (0.8 / 1.0 / 1.4)</code></div>
<div><b>⚖️ Còn dư/thiếu</b><code>ngân sách − tổng chi phí</code></div>
<div style="grid-column:1/-1"><b>🧋 Quy đổi “đơn vị sinh viên”</b><code>số tiền dư/thiếu ÷ giá 1 ly trà sữa (khoảng {money(MILK_TEA)}đ) hoặc 1 bát phở (khoảng {money(PHO)}đ)</code></div>
</div>
<p class="note"><b>Về dữ liệu:</b> Số liệu{source}{date}, chỉ mang tính tham khảo và dùng cho mục đích học tập. Ảnh thành phố từ Wikimedia Commons.</p>""")

# ---------- Section 7: Góp ý từ cộng đồng ----------
section("cong-dong", "Cộng đồng", "Biết địa điểm nào hay? Chia sẻ cùng tụi mình nhé!",
        "Chia sẻ địa điểm yêu thích, chi phí tham khảo và trải nghiệm của bạn để giúp cộng đồng "
        "lên kế hoạch du lịch dễ dàng hơn.")
CM_COLS = ["city", "place", "cost", "rating", "comment"]


def load_community():
    return pd.read_csv(COMMUNITY_CSV) if COMMUNITY_CSV.exists() else pd.DataFrame(columns=CM_COLS)


f_col, l_col = st.columns([1, 1.2], gap="large")
with f_col, st.form("gop_y", clear_on_submit=True):
    f_city = st.selectbox("Thành phố", df["city"].tolist())
    f_place = st.text_input("Tên địa điểm", max_chars=80)
    f_cost = st.number_input("Chi phí tham khảo mỗi người (VNĐ)", min_value=0, max_value=50_000_000, step=10_000)
    f_rate = st.slider("Đánh giá", 1, 5, 5)
    f_cmt = st.text_area("Nhận xét", max_chars=300)
    if st.form_submit_button("Gửi góp ý", type="primary"):
        if not f_place.strip():
            st.warning("Bạn nhập tên địa điểm giúp tụi mình nhé!")
        else:
            # shortcut: lưu file CSV cạnh app; Streamlit Cloud xoá file này khi app khởi động lại, cần lâu dài thì chuyển sang Google Sheet
            new = pd.DataFrame([[f_city, f_place.strip(), f_cost, f_rate, f_cmt.strip()]], columns=CM_COLS)
            pd.concat([load_community(), new]).to_csv(COMMUNITY_CSV, index=False)
            st.success("Cảm ơn bạn! Góp ý đã được ghi lại.")
with l_col:
    cm_city = st.selectbox("Xem góp ý cho thành phố", df["city"].tolist(), key="cm_city")
    cm = load_community()
    cm = cm[cm["city"] == cm_city]
    if cm.empty:
        st.html(f'<p class="hint">Chưa có góp ý cho {cm_city}. Bạn là người đầu tiên nhé!</p>')
    for _, g in cm.iloc[::-1].head(10).iterrows():
        cmt = html.escape(g["comment"]) if isinstance(g["comment"], str) else ""
        st.html(f'<div class="cm-card"><b>{html.escape(str(g["place"]))}</b> · {cm_city}<br>'
                f'💰 ~{money(g["cost"])} VNĐ/người · {"⭐" * int(g["rating"])}<br>'
                f'<span style="color:var(--muted)">{"“" + cmt + "”" if cmt else ""}</span></div>')
    st.caption("Chi phí do người dùng nhập chưa được kiểm chứng, nên chỉ hiển thị ở mục riêng, "
               "không đưa vào phép tính ngân sách chính.")

# ---------- Section 8: Về nhóm & Footer ----------
team = f" của nhóm {TEAM_NAME}" if TEAM_NAME else ""
extra = (f"<p><b>Thành viên:</b> {MEMBERS}</p>" if MEMBERS else "") + \
        (f'<p style="font-size:.85rem">Nguồn dữ liệu: {DATA_SOURCE}'
         f'{" · Ngày lấy số liệu: " + DATA_DATE if DATA_DATE else ""}</p>' if DATA_SOURCE else "")
st.html(f"""<div class="foot" id="ve-nhom">
<div class="logo">ĐI ĐÂU <span>VỪA TÚI</span></div>
<div class="slogan">Đi xa hơn, lo ít hơn.</div>
<p>Đi Đâu Vừa Túi là dự án{team} môn Lập trình Python, FTU. Tụi mình muốn việc lên kế hoạch du lịch bớt đau đầu và vừa với túi tiền của sinh viên.</p>
{extra}
<div class="dis">Chi phí trên website chỉ mang tính tham khảo, có thể thay đổi theo thời điểm và nhu cầu thực tế.</div>
</div>""")
