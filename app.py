"""
📊 A股每日简评 — 专业版
上传中信晨报PDF → akShare实时行情 → DeepSeek AI研判 → 下载PDF
"""
import streamlit as st
import sys, os, traceback
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import run_pipeline, fetch_market_data

def _weekday_cn(w):
    return ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][w]

st.set_page_config(page_title="A股每日简评", page_icon="📊", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""<style>
.stApp{background:#0E1117;}
.card{background:#1A1D24;border-radius:10px;padding:16px 22px;margin:8px 0;border-left:3px solid #EF5350;}
.card.green{border-left-color:#26A69A}
.card h3{color:#EF5350;font-size:15px;margin:0 0 8px;}
.card.green h3{color:#26A69A}
.card p{color:#CCC;font-size:14px;line-height:1.9;margin:0 0 3px;}
.mbox{flex:1;min-width:80px;background:#1A1D24;border-radius:8px;padding:9px;text-align:center;}
.mbox .v{font-size:17px;font-weight:700}.mbox .l{font-size:9px;color:#888;margin-top:2px}
.mbox.up .v{color:#EF5350}.mbox.down .v{color:#26A69A}
.risk{background:rgba(255,167,38,0.08);border-radius:8px;padding:12px 16px;color:#FFA726;font-size:13px;line-height:1.7;}
.stButton>button{background:#EF5350;color:#fff;border:none;border-radius:8px;padding:8px 20px;font-weight:600}
@media(max-width:768px){.card{padding:10px 14px}.card p{font-size:13px}}
</style>""", unsafe_allow_html=True)

for k, v in {'done': False, 'processing': False, 'result': None, 'error': None}.items():
    if k not in st.session_state:
        st.session_state[k] = v

today = date.today()

st.markdown("<h1 style='color:#EF5350;margin:0;'>📊 A股每日简评</h1>", unsafe_allow_html=True)
st.markdown(f"<p style='color:#888;font-size:12px;margin-top:2px;'>中信晨会 × akShare实时行情 × DeepSeek AI研判 &nbsp;|&nbsp; {today.strftime('%Y.%m.%d')} {_weekday_cn(today.weekday())}</p>", unsafe_allow_html=True)
st.markdown("---")

# ── 实时行情 ──
@st.cache_data(ttl=300)
def _live():
    return fetch_market_data()

mkt_raw = _live()
live = not mkt_raw.get('_fallback', True)

mkt = [
    ('上证', f"{mkt_raw.get('sh',{}).get('price',0):.2f}", f"{mkt_raw.get('sh',{}).get('chg',0):+.2f}%",
     'up' if mkt_raw.get('sh',{}).get('chg',0) >= 0 else 'down'),
    ('深证', f"{mkt_raw.get('sz',{}).get('price',0):.2f}", f"{mkt_raw.get('sz',{}).get('chg',0):+.2f}%",
     'up' if mkt_raw.get('sz',{}).get('chg',0) >= 0 else 'down'),
    ('创业板', f"{mkt_raw.get('cy',{}).get('price',0):.2f}", f"{mkt_raw.get('cy',{}).get('chg',0):+.2f}%",
     'up' if mkt_raw.get('cy',{}).get('chg',0) >= 0 else 'down'),
    ('科创50', f"{mkt_raw.get('kc',{}).get('price',0):.2f}", f"{mkt_raw.get('kc',{}).get('chg',0):+.2f}%",
     'up' if mkt_raw.get('kc',{}).get('chg',0) >= 0 else 'down'),
    ('沪深300', f"{mkt_raw.get('hs',{}).get('price',0):.2f}", f"{mkt_raw.get('hs',{}).get('chg',0):+.2f}%",
     'up' if mkt_raw.get('hs',{}).get('chg',0) >= 0 else 'down'),
    ('北向', f"{mkt_raw.get('nb',{}).get('flow','--')}亿" if mkt_raw.get('nb') else '--', '',
     'flat'),
]
cols = st.columns(len(mkt))
for i, (name, val, chg, d) in enumerate(mkt):
    clr = '#EF5350' if d == 'up' else ('#26A69A' if d == 'down' else '#FFA726')
    with cols[i]:
        st.markdown(f"<div class='mbox {d}'><div style='font-size:8px;color:#888;'>{name}</div><div class='v' style='color:{clr};font-size:13px;'>{val}</div><div class='l'>{chg}</div></div>", unsafe_allow_html=True)

st.caption(f"{'🟢 实时' if live else '🟡 缓存'} · akShare Sina/EM · DeepSeek")

st.markdown("---")

# ── 上传 ──
u1, u2 = st.columns([1, 1])
with u1:
    up = st.file_uploader("📎 上传中信晨会PDF", type='pdf')
with u2:
    st.info("💡 上传晨报 → 抓取实时行情 → AI研判 → 下载PDF。风格：极简·专业。")

btn = st.button("🚀 生成今日简评", disabled=(up is None), use_container_width=True)

if btn and up and not st.session_state.processing:
    st.session_state.processing = True
    st.session_state.error = None
    with st.spinner("📡 抓取行情中... 🧠 AI研判中..."):
        try:
            result = run_pipeline(up.read())
            st.session_state.result = result
            st.session_state.done = True
        except Exception as e:
            st.session_state.error = f"{e}\n{traceback.format_exc()}"
        finally:
            st.session_state.processing = False

if st.session_state.error:
    st.error(f"❌ 生成失败：{st.session_state.error}")

if st.session_state.done and st.session_state.result:
    r = st.session_state.result
    st.markdown("---")

    live_badge = "🟢 实时" if r.get('market_is_live') else "🟡 缓存"
    st.caption(f"{live_badge} · DeepSeek · {datetime.now().strftime('%H:%M:%S')}")

    briefing = r['briefing']
    lines = briefing.strip().split('\n')
    items, dirs, etfs, risks = [], [], [], []
    phase = 'items'
    for line in lines:
        line = line.strip()
        if not line: continue
        if '|' in line and len(line.split('|')) >= 2:
            phase = 'dirs'; dirs.append(line); continue
        if any(k in line for k in ['ETF', 'etf']) and any(c in line for c in ['588', '159', 'etf']):
            etfs.append(line); continue
        if any(k in line for k in ['风险', '止损', '注意', '风控', '⚠', '回调']):
            risks.append(line); continue
        if phase == 'items':
            items.append(line)

    st.markdown('<div class="card"><h3>📋 今日简评</h3><ol style="margin:0;padding-left:18px;color:#CCC;">', unsafe_allow_html=True)
    for item in items:
        clean = item.strip()
        for i in range(1, 10):
            clean = clean.replace(f'{i}. ', '').replace(f'{i}.', '')
        if clean:
            st.markdown(f'<li style="margin-bottom:6px;">{clean}</li>', unsafe_allow_html=True)
    st.markdown('</ol></div>', unsafe_allow_html=True)

    if dirs:
        st.markdown('<div class="card green"><h3>方向与标的</h3>', unsafe_allow_html=True)
        dir_data = [{'方向': p[0].strip(), '标的': p[1].strip(), '逻辑': p[2].strip()}
                     for d in dirs if len(p := [x.strip() for x in d.split('|')]) >= 3]
        if dir_data:
            st.dataframe(dir_data, hide_index=True, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    if etfs:
        st.markdown(f'<div class="card green"><h3>💡 ETF 省力方案</h3><p>{" ".join(etfs)}</p></div>', unsafe_allow_html=True)

    if risks:
        st.markdown(f'<div class="risk">⚠️ {" ".join(risks)}</div>', unsafe_allow_html=True)

    st.markdown("---")
    if os.path.exists(r['pdf_path']):
        with open(r['pdf_path'], 'rb') as f:
            st.download_button("📥 下载PDF报告", f.read(),
                               os.path.basename(r['pdf_path']),
                               'application/pdf', use_container_width=True)

else:
    st.markdown("<div style='text-align:center;padding:80px;color:#555;'><p style='font-size:48px;'>📊</p><p>上传中信晨会PDF → 点生成 → 得简评</p></div>", unsafe_allow_html=True)

st.markdown("---")
st.markdown("<p style='text-align:center;color:#555;font-size:11px;'>中信证券 · akShare(Sina/EM) · DeepSeek · Streamlit<br/>⚠️ AI研判Demo，不构成投资建议</p>", unsafe_allow_html=True)
