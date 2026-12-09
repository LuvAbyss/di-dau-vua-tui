"""Đi Đâu Vừa Túi – chạy: streamlit run app.py"""
from urllib.parse import quote

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core import (MILK_TEA, PHO, STYLES, cost_parts, load_cities, money, rank,
                  suggest_fix, trip_total, verdict)

# --- Cấu hình nhóm: điền vào trước khi nộp ---
TEAM_NAME = "[Tên nhóm]"
MEMBERS = "[Danh sách thành viên]"
DATA_SOURCE = "[nguồn]"
DATA_DATE = "[ngày lấy số liệu]"
FORM_URL = ""        # link Google Form góp ý địa điểm
SHEET_CSV_URL = ""   # link Google Sheet xuất CSV (File > Share > Publish to web > CSV)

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
:root{--navy:#2E4558;--blue:#6889B2;--bg:#F3F6FC;--accent:#B75F41;--green:#2F9E6B;--yellow:#D99A1E;--red:#E0605A;}
html,body,[class*="st-"],.stMarkdown,button,input,h1,h2,h4{font-family:'Be Vietnam Pro',sans-serif;}
header[data-testid="stHeader"],footer,#MainMenu{display:none;}
.block-container{max-width:1180px;padding-top:1rem;padding-bottom:0;}
html{scroll-behavior:smooth;}
a{color:var(--accent);}
/* hero */
.hero{position:relative;border-radius:28px;overflow:hidden;min-height:540px;color:#fff;}
.hero .shade{position:absolute;inset:0;background:linear-gradient(90deg,rgba(46,69,88,.88) 0%,rgba(46,69,88,.55) 55%,rgba(46,69,88,.15) 100%);}
.hero .inner{position:relative;padding:28px 44px 56px;}
.nav{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;}
.logo{font-weight:800;letter-spacing:.08em;font-size:1.05rem;color:#fff;}
.logo span{color:#F2B59E;}
.nav a{color:#fff;text-decoration:none;font-size:.92rem;margin-left:26px;opacity:.85;}
.nav a:hover{opacity:1;text-decoration:underline;}
.hero h1{font-size:clamp(2.2rem,4.6vw,3.6rem);line-height:1.1;font-weight:800;margin:90px 0 18px;max-width:640px;color:#fff;}
.hero p{font-size:1.1rem;max-width:520px;line-height:1.6;opacity:.92;}
.cta{display:inline-block;margin-top:26px;background:var(--accent);color:#fff!important;padding:15px 28px;border-radius:999px;font-weight:600;text-decoration:none;box-shadow:0 10px 24px rgba(183,95,65,.35);}
.cta:hover{filter:brightness(1.08);}
.features{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin:-54px 28px 0;position:relative;}
.feat{background:#fff;border-radius:20px;padding:22px 22px;box-shadow:0 14px 34px rgba(46,69,88,.12);}
.feat .ic{width:42px;height:42px;border-radius:12px;background:var(--bg);display:grid;place-items:center;font-size:1.3rem;margin-bottom:12px;}
.feat b{display:block;color:var(--navy);margin-bottom:6px;}
.feat span{color:#5d7186;font-size:.92rem;line-height:1.5;}
@media(max-width:760px){.features{grid-template-columns:1fr;margin:16px 0 0}.nav a{margin:0 14px 0 0}.hero .inner{padding:24px}}
/* sections */
.sec-head{margin:70px 0 18px;}
.sec-head .kicker{color:var(--accent);font-weight:700;letter-spacing:.14em;font-size:.78rem;text-transform:uppercase;}
.sec-head h2{color:var(--navy);font-size:2rem;font-weight:800;margin:6px 0 8px;padding:0;}
.sec-head p{color:#5d7186;max-width:720px;margin:0;}
div[data-testid="stVerticalBlockBorderWrapper"]:has(> div > div > div > .card-flag){background:#fff;border:none;border-radius:22px;box-shadow:0 10px 30px rgba(46,69,88,.08);}
.stButton > button[kind="primary"]{border-radius:999px;padding:.65rem 1.6rem;font-weight:600;}
.stButton > button{border-radius:999px;}
/* bảng xếp hạng */
.rank{width:100%;border-collapse:separate;border-spacing:0 8px;}
.rank th{text-align:left;font-size:.78rem;text-transform:uppercase;letter-spacing:.08em;color:#7d8fa3;padding:0 16px;font-weight:600;}
.rank td{background:#fff;padding:14px 16px;color:var(--navy);}
.rank td:first-child{border-radius:14px 0 0 14px;font-family:'JetBrains Mono',monospace;font-weight:700;color:var(--blue);}
.rank td:last-child{border-radius:0 14px 14px 0;}
.rank td.num{font-family:'JetBrains Mono',monospace;}
.rank tr.sel td{background:#FBEFEA;}
.rank .city{font-weight:700;}
.pos{color:var(--green);} .neg{color:var(--red);}
.badge{display:inline-block;padding:4px 12px;border-radius:999px;font-size:.82rem;font-weight:600;}
.b-green{background:#E3F4EC;color:var(--green);} .b-yellow{background:#FBF0DA;color:#B37D10;} .b-red{background:#FBE5E4;color:#C94943;}
.hint{color:#7d8fa3;font-size:.9rem;margin:6px 0 4px;}
/* vé */
.ticket{display:flex;background:#fff;border-radius:22px;box-shadow:0 14px 34px rgba(46,69,88,.12);overflow:hidden;}
.t-main{flex:1;padding:26px 30px;}
.t-stub{width:140px;padding:26px 18px;border-left:2px dashed #C9D4E5;position:relative;background:#FBFCFE;display:flex;flex-direction:column;justify-content:space-between;}
.t-stub:before,.t-stub:after{content:"";position:absolute;left:-13px;width:24px;height:24px;border-radius:50%;background:var(--bg);}
.t-stub:before{top:-12px;} .t-stub:after{bottom:-12px;}
.t-top{font-size:.75rem;letter-spacing:.2em;font-weight:700;color:var(--accent);}
.t-route{display:flex;align-items:center;gap:18px;margin:14px 0 6px;}
.t-route small{display:block;font-size:.7rem;color:#7d8fa3;letter-spacing:.12em;}
.t-route b{font-family:'JetBrains Mono',monospace;font-size:1.45rem;color:var(--navy);white-space:nowrap;}
.t-route .plane{flex:1;border-top:2px dashed #C9D4E5;position:relative;height:0;}
.t-route .plane span{position:absolute;left:50%;top:-15px;transform:translateX(-50%);background:#fff;padding:0 8px;color:var(--accent);font-size:1.2rem;}
.t-info{color:#5d7186;font-size:.92rem;margin-bottom:16px;}
.t-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px 24px;border-top:1px solid #E6ECF5;padding-top:16px;}
.t-grid small{display:block;font-size:.72rem;text-transform:uppercase;letter-spacing:.1em;color:#7d8fa3;}
.t-grid b{font-family:'JetBrains Mono',monospace;color:var(--navy);font-size:1.05rem;}
.t-grid em{display:block;font-style:normal;color:#7d8fa3;font-size:.8rem;}
.t-foot{margin-top:18px;font-weight:700;color:var(--navy);font-size:.9rem;}
.barcode{height:56px;background:repeating-linear-gradient(90deg,var(--navy) 0 2px,transparent 2px 4px,var(--navy) 4px 7px,transparent 7px 9px,var(--navy) 9px 10px,transparent 10px 13px);opacity:.85;border-radius:4px;}
.t-stub .mono{font-family:'JetBrains Mono',monospace;color:var(--navy);font-size:.85rem;line-height:1.7;}
@media(max-width:760px){.ticket{flex-direction:column}.t-stub{width:auto;border-left:none;border-top:2px dashed #C9D4E5}.t-stub:before,.t-stub:after{display:none}}
.metric{background:#fff;border-radius:18px;padding:18px 20px;box-shadow:0 8px 24px rgba(46,69,88,.08);height:100%;}
.metric small{color:#7d8fa3;font-size:.78rem;text-transform:uppercase;letter-spacing:.08em;}
.metric b{display:block;font-family:'JetBrains Mono',monospace;font-size:1.35rem;color:var(--navy);margin:6px 0 2px;}
.metric span{color:#7d8fa3;font-size:.82rem;}
.status{border-radius:16px;padding:16px 20px;font-weight:500;margin:16px 0;}
.s-green{background:#E3F4EC;color:#1F6E4A;border-left:5px solid var(--green);}
.s-yellow{background:#FBF0DA;color:#8A5E08;border-left:5px solid var(--yellow);}
.s-red{background:#FBE5E4;color:#9B2F2A;border-left:5px solid var(--red);}
.fixbox{background:#fff;border-radius:20px;padding:22px 26px;border:2px solid #F2D3C7;margin-top:8px;}
.fixbox h4{color:var(--accent);margin:0 0 6px;padding:0;font-size:1.2rem;}
.fixbox ol{color:#5d7186;margin:8px 0;}
.fixbox .tip{background:var(--bg);border-radius:12px;padding:12px 16px;color:var(--navy);font-weight:600;}
/* cách tính */
.formula{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;}
.formula div{background:#fff;border-radius:16px;padding:16px 20px;color:var(--navy);box-shadow:0 6px 18px rgba(46,69,88,.06);}
.formula b{display:block;color:var(--accent);margin-bottom:4px;}
.formula code{background:none;color:#5d7186;font-family:'JetBrains Mono',monospace;font-size:.86rem;padding:0;white-space:normal;}
@media(max-width:760px){.formula{grid-template-columns:1fr}}
.note{color:#7d8fa3;font-size:.88rem;margin-top:14px;}
.cm-card{background:#fff;border-radius:16px;padding:16px 20px;box-shadow:0 6px 18px rgba(46,69,88,.06);margin-bottom:12px;}
/* footer */
.foot{margin:80px -1rem 0;background:var(--navy);color:#C9D4E5;padding:48px 44px 30px;border-radius:28px 28px 0 0;}
.foot .logo{margin-bottom:12px;}
.foot .slogan{font-size:1.6rem;font-weight:800;color:#fff;margin:4px 0 18px;}
.foot p{max-width:720px;line-height:1.6;font-size:.94rem;}
.foot .dis{border-top:1px solid rgba(255,255,255,.15);margin-top:24px;padding-top:16px;font-size:.82rem;opacity:.8;}
</style>
""")

df = load_cities()
ss = st.session_state
ss.setdefault("searched", False)
ss.setdefault("show_fix", False)
ss.setdefault("style", "Vừa phải")
ss.setdefault("days", 3)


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
<g stroke="#A9BCD6" stroke-width="3" fill="none" opacity=".6"><path d="M80 450 q20 -8 40 0 t40 0"/><path d="M420 480 q20 -8 40 0 t40 0"/><path d="M760 455 q20 -8 40 0 t40 0"/><path d="M1020 495 q20 -8 40 0 t40 0"/></g>
<g fill="#2E4558"><path d="M960 420 L960 360 L1050 360 L1050 420Z"/><path d="M940 365 L1005 325 L1070 365Z"/><path d="M965 330 L1005 300 L1045 330Z"/><rect x="995" y="385" width="20" height="35" fill="#B75F41"/></g>
<g fill="#B75F41"><circle cx="975" cy="378" r="6"/><circle cx="1035" cy="378" r="6"/></g>
<path d="M700 470 l60 0 l-10 14 l-40 0Z M728 470 l0 -44 l22 34Z" fill="#F3F6FC" opacity=".85"/>
</svg>"""

st.html(f"<style>.hero{{background:url(\"data:image/svg+xml,{quote(HERO_ART.strip())}\") center/cover;}}</style>")
st.html(f"""
<div class="hero"><div class="shade"></div>
<div class="inner">
<div class="nav"><div class="logo">ĐI ĐÂU <span>VỪA TÚI</span></div>
<div><a href="#lap-du-toan">Lập dự toán</a><a href="#xep-hang">Xếp hạng điểm đến</a><a href="#cach-tinh">Cách tính chi phí</a><a href="#ve-nhom">Về nhóm</a></div></div>
<h1>Chốt kèo đúng gu – Chi tiêu đúng túi.</h1>
<p>Có tiền rồi mà chưa biết đi đâu? Nhập ngân sách và số ngày, Đi Đâu Vừa Túi sẽ tính chi phí và chỉ cho bạn những điểm đến vừa vặn nhất với túi tiền.</p>
<a class="cta" href="#lap-du-toan">Bắt đầu tính ngân sách →</a>
</div></div>
<div class="features">
<div class="feat"><div class="ic">💸</div><b>Nhập túi tiền, web chọn nơi đi</b><span>Không cần biết trước điểm đến, web xếp hạng giúp bạn.</span></div>
<div class="feat"><div class="ic">🚨</div><b>Cảnh báo trước khi đặt vé</b><span>Biết ngay chuyến đi dư hay thiếu bao nhiêu.</span></div>
<div class="feat"><div class="ic">🛠️</div><b>Tự sửa kế hoạch</b><span>Thiếu tiền? Web gợi ý cách chỉnh nhỏ nhất để vừa túi.</span></div>
</div>
""")

# ---------- Section 2: Thiết lập chuyến đi ----------
section("lap-du-toan", "Bước 1", "1. Cho tụi mình biết túi tiền của bạn",
        "Nhập ngân sách cho cả nhóm, phần còn lại để tụi mình lo.")
with st.container(border=True):
    st.html('<span class="card-flag"></span>')
    c1, c2, c3 = st.columns([1.3, 1, 1])
    budget = c1.number_input("Ngân sách tối đa (VNĐ)", min_value=0, step=500_000, value=None,
                             placeholder="Ví dụ: 5.000.000", key="budget")
    people = c2.number_input("Số người", min_value=1, max_value=30, value=1, step=1, key="people")
    origin = c3.radio("Điểm xuất phát", ["Hà Nội", "TP.HCM"], horizontal=True, key="origin")
    days = st.slider("Số ngày", 1, 14, key="days")
    style = st.radio("Phong cách chi tiêu", list(STYLES), horizontal=True, key="style",
                     captions=list(STYLE_DESC.values()))
    if st.button("Tìm điểm đến vừa túi", type="primary"):
        ss.searched = True
        ss.show_fix = False
    if budget:
        st.caption(f"Ngân sách: **{money(budget)} VNĐ** · {days} ngày · {people} người")

if ss.searched and not budget:
    st.warning("Bạn chưa nhập ngân sách kìa, cho tụi mình một con số nhé!")

# ---------- Section 3: Bảng xếp hạng ----------
section("xep-hang", "Bước 2",
        f"2. Với {money(budget) if budget else '[Ngân sách]'} VNĐ, bạn đi đâu được?",
        "Web quét toàn bộ 8 thành phố trong dữ liệu với cùng số ngày, số người và phong cách bạn chọn, "
        "rồi xếp từ nơi tiết kiệm nhất đến nơi sát ngân sách nhất.")

if not (ss.searched and budget):
    st.html('<p class="hint">👆 Nhập ngân sách rồi bấm <b>Tìm điểm đến vừa túi</b> để xem bảng xếp hạng.</p>')
else:
    ranked = rank(df, budget, origin, days, people, style)
    if ranked["total"].min() > budget:
        st.warning("Với số tiền này thì chưa điểm nào trong danh sách vừa túi, nhưng bấm Sửa giúp tui "
                   "ở bên dưới để xem cách điều chỉnh nhé.")
    sel = ss.get("city")
    rows = ""
    for i, r in ranked.iterrows():
        icon, label = VERDICT[r["verdict"]]
        sign = "+" if r["diff"] >= 0 else "−"
        cls = "pos" if r["diff"] >= 0 else "neg"
        rows += (f'<tr class="{"sel" if r["city"] == sel else ""}"><td>#{i + 1}</td>'
                 f'<td class="city">{r["city"]}</td><td>{r["region"]}</td>'
                 f'<td class="num">{money(r["total"])}</td>'
                 f'<td class="num {cls}">{sign}{money(abs(r["diff"]))}</td>'
                 f'<td><span class="badge b-{r["verdict"]}">{icon} {label}</span></td></tr>')
    st.html('<table class="rank"><tr><th>Hạng</th><th>Điểm đến</th><th>Vùng miền</th>'
            f'<th>Tổng chi phí (VNĐ)</th><th>Còn dư/thiếu</th><th>Đánh giá</th></tr>{rows}</table>')
    st.html('<p class="hint">Bấm vào một điểm đến để xem <b>Vé du lịch</b> chi tiết.</p>')
    # shortcut: thứ tự lựa chọn cố định theo CSV để widget giữ trạng thái khi bảng đổi thứ hạng
    city = st.pills("Chọn điểm đến", df["city"].tolist(), key="city", label_visibility="collapsed")

    # ---------- Section 4: Vé du lịch ----------
    if city:
        row = df[df["city"] == city].iloc[0]
        parts = cost_parts(row, origin, days, people, style)
        total = sum(parts.values())
        diff = budget - total
        v = verdict(diff, budget)
        sign = "+" if diff >= 0 else "−"
        teas = abs(diff) / MILK_TEA
        phos = abs(diff) / PHO

        section("ve", "Bước 3", "Vé du lịch của bạn")
        left, right = st.columns([1.9, 1])
        with left:
            st.html(f"""
<div class="ticket"><div class="t-main">
<div class="t-top">CHUYẾN ĐI CỦA BẠN</div>
<div class="t-route"><div><small>TỪ</small><b>{origin.upper()}</b></div><div class="plane"><span>✈</span></div><div><small>ĐẾN</small><b>{city.upper()}</b></div></div>
<div class="t-info">{days} ngày | {people} người | Phong cách {style}</div>
<div class="t-grid">
<div><small>Tổng chi phí</small><b>{money(total)} VNĐ</b></div>
<div><small>Bình quân</small><b>{money(total / people)} VNĐ/người</b><em>≈ {money(total / people / days)} VNĐ/ngày</em></div>
<div><small>Ngân sách</small><b>{money(budget)} VNĐ</b></div>
<div><small>Còn dư/thiếu</small><b class="{'pos' if diff >= 0 else 'neg'}">{sign}{money(abs(diff))} VNĐ</b><em>≈ {teas:.0f} ly trà sữa · {phos:.0f} bát phở</em></div>
</div>
<div class="t-foot">Đi Đâu Vừa Túi – Chốt kèo đúng gu!</div>
</div>
<div class="t-stub"><div class="mono">{origin[:3].upper()} → {city[:3].upper()}<br>{days}N · {people}P<br>{style.upper()}</div><div class="barcode"></div></div></div>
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
                f'<span>đã tính cho {people} người trong {days} ngày</span></div>')
        m2.html(f'<div class="metric"><small>Bình quân mỗi người</small><b>{money(total / people)} VNĐ</b>'
                f'<span>≈ {money(total / people / days)} VNĐ/ngày</span></div>')
        m3.html(f'<div class="metric"><small>Chênh lệch ngân sách</small>'
                f'<b class="{"pos" if diff >= 0 else "neg"}">{sign}{money(abs(diff))} VNĐ</b>'
                f'<span>≈ {teas:.0f} ly trà sữa 🧋</span></div>')

        msg = {
            "green": f"Chuyến này nằm gọn trong tầm tay! Bạn còn dư {money(diff)} VNĐ, đủ để dự phòng phát sinh hoặc nâng lên mức Thoải mái.",
            "yellow": f"Vừa khít ngân sách! Còn dư {money(diff)} VNĐ, hãy canh kỹ khoản ăn uống và mua sắm nhé.",
            "red": f"Ví đang khóc rồi 🥲 Bạn thiếu {money(-diff)} VNĐ. Thử bấm Sửa giúp tui để mình tìm cách cứu nhé.",
        }[v]
        st.html(f'<div class="status s-{v}">{VERDICT[v][0]} {msg}</div>')

        # ---------- Section 5: Sửa giúp tui ----------
        if diff < 0:
            if st.button("🛠️ Sửa giúp tui", type="primary"):
                ss.show_fix = True
            if ss.show_fix:
                fix = suggest_fix(df, city, budget, origin, days, people, style)
                tip = fix[0] if fix else ("Mình đã thử hết rồi mà vẫn chưa đủ 😅 Bạn thử tăng ngân sách "
                                          "một chút hoặc giảm số người nhé.")
                st.html(f"""<div class="fixbox"><h4>Thiếu {money(-diff)} VNĐ? Để tụi mình thử giúp.</h4>
<p style="color:#5d7186;margin:0">Web thử lần lượt vài cách điều chỉnh nhỏ và chọn cách đầu tiên đủ để vừa túi:</p>
<ol><li>Giảm phong cách chi tiêu xuống một bậc</li><li>Bớt 1 ngày</li><li>Chuyển sang điểm đến rẻ nhất trong bảng xếp hạng</li></ol>
<div class="tip">💡 {tip}</div></div>""")

                def apply_fix(changes):
                    ss.update(changes)
                    ss.show_fix = False

                b1, b2, _ = st.columns([1, 1, 2])
                if fix:
                    b1.button("Áp dụng gợi ý này", type="primary", on_click=apply_fix, args=(fix[1],))
                b2.button("Giữ nguyên kế hoạch", on_click=lambda: ss.update(show_fix=False))

# ---------- Section 6: Cách tính chi phí ----------
section("cach-tinh", "Minh bạch", "Tụi mình tính như thế nào?",
        "Mọi phép tính đều là cộng, trừ, nhân, chia, và bạn có thể tự kiểm tra lại.")
st.html(f"""<div class="formula">
<div><b>🚌 Di chuyển</b><code>giá vé khứ hồi mỗi người × số người</code></div>
<div><b>🏨 Lưu trú</b><code>giá phòng mỗi đêm × số đêm × số phòng (2 người/phòng, làm tròn lên)</code></div>
<div><b>🍜 Ăn uống</b><code>chi phí ăn mỗi ngày × số ngày × số người</code></div>
<div><b>🎡 Vui chơi</b><code>chi phí vui chơi mỗi ngày × số ngày × số người</code></div>
<div><b>🧮 Tổng chi phí</b><code>(4 khoản trên) × hệ số phong cách (0.8 / 1.0 / 1.4)</code></div>
<div><b>⚖️ Còn dư/thiếu</b><code>ngân sách − tổng chi phí</code></div>
<div style="grid-column:1/-1"><b>🧋 Quy đổi “đơn vị sinh viên”</b><code>số tiền dư/thiếu ÷ giá 1 ly trà sữa (khoảng {money(MILK_TEA)}đ) hoặc 1 bát phở (khoảng {money(PHO)}đ)</code></div>
</div>
<p class="note"><b>Về dữ liệu:</b> Số liệu là dữ liệu mẫu do nhóm tự tổng hợp từ {DATA_SOURCE} vào ngày {DATA_DATE}, dùng cho mục đích học tập.</p>""")

# ---------- Section 7: Góp ý từ cộng đồng ----------
section("cong-dong", "Cộng đồng", "Bạn biết chỗ nào hay? Chỉ cho tụi mình với!",
        "Ai cũng có thể gợi ý một địa điểm, ghi chi phí ước tính và để lại nhận xét. Tụi mình duyệt xong mới hiển thị.")
if FORM_URL:
    st.link_button("Góp ý địa điểm", FORM_URL, type="primary")
    st.caption("Sau khi gửi form: Cảm ơn bạn! Gợi ý sẽ xuất hiện sau khi tụi mình duyệt.")
else:
    st.caption("Nút góp ý sẽ hiện khi nhóm điền FORM_URL trong app.py.")


@st.cache_data(ttl=300)
def load_community(url):
    try:
        cm = pd.read_csv(url)
    except Exception:
        return pd.DataFrame()
    # Cột theo Google Form: Thành phố, Tên địa điểm, Chi phí, Đánh giá, Nhận xét, Duyệt
    return cm[cm["Duyệt"].astype(str).str.upper() == "TRUE"]


cm_city = st.selectbox("Xem gợi ý cho thành phố", df["city"].tolist(), key="cm_city")
cm = load_community(SHEET_CSV_URL) if SHEET_CSV_URL else pd.DataFrame()
cm = cm[cm["Thành phố"] == cm_city] if not cm.empty else cm
if cm.empty:
    st.html(f'<p class="hint">Chưa có gợi ý cho {cm_city}. Bạn là người đầu tiên nhé!</p>')
else:
    for place, g in cm.groupby("Tên địa điểm"):
        st.html(f'<div class="cm-card"><b>{place}</b> · {cm_city}<br>'
                f'💰 ~{money(g["Chi phí"].mean())} VNĐ/người · ⭐ {g["Đánh giá"].mean():.1f}<br>'
                f'<span style="color:#5d7186">“{g["Nhận xét"].iloc[-1]}”</span></div>')
st.caption("Chi phí do người dùng nhập chưa được kiểm chứng, nên chỉ hiển thị ở mục riêng, "
           "không đưa vào phép tính ngân sách chính.")

# ---------- Section 8: Về nhóm & Footer ----------
st.html(f"""<div class="foot" id="ve-nhom">
<div class="logo">ĐI ĐÂU <span>VỪA TÚI</span></div>
<div class="slogan">Đi xa hơn, lo ít hơn.</div>
<p>Đi Đâu Vừa Túi là dự án của nhóm {TEAM_NAME}, môn Lập trình Python, FTU. Tụi mình muốn việc lên kế hoạch du lịch bớt đau đầu và vừa với túi tiền của sinh viên.</p>
<p><b>Thành viên:</b> {MEMBERS}</p>
<p style="font-size:.85rem">Nguồn dữ liệu: {DATA_SOURCE} · Ngày lấy số liệu: {DATA_DATE}</p>
<div class="dis">Chi phí trên website chỉ mang tính tham khảo, có thể thay đổi theo thời điểm và nhu cầu thực tế.</div>
</div>""")
