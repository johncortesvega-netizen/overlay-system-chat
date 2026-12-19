import streamlit as st
from overlays import OVERLAYS
from skeleton_motor import check
from receipts import find
from db import db_status,fetch_table
st.set_page_config(page_title="Overlay System Chat",page_icon="🧶",layout="centered")
st.markdown("""<style>.stApp{background:radial-gradient(circle at top,#5a0f18,#1a0508 60%);color:#f3e9d2} h1{color:#d4af37!important} .stButton button{background:#2a0a0e;color:#f3e9d2;border:1px solid #c9a227} .banner{border:1px solid #c9a227;padding:10px;text-align:center;border-radius:12px}.stMarkdown,.stTextArea,.stButton{text-align:center!important} .stMarkdown p{text-align:center!important}h1,h2,h3{text-align:center!important}</style>""",unsafe_allow_html=True)
st.image("assets/header-poster.webp",use_container_width=True)
st.subheader("Chat Receipts")
st.caption("Backbone + Skeleton = Overlay System · Keeping truth anchored while exploring.")
names=list(OVERLAYS)
if "started" not in st.session_state:
 st.markdown("<center><h2>Welcome to the Overlay System</h2><p>Please pick your overlay</p></center>",unsafe_allow_html=True)
 cols=st.columns(3)
 for i,n in enumerate(names):
  if cols[i%3].button(n,use_container_width=True): st.session_state.overlay=n; st.session_state.started=True; st.rerun()
 st.image("assets/crest-banner.webp",use_container_width=True); st.stop()
if "overlay" not in st.session_state: st.session_state.overlay="Aletheia"
covers={"Myth Resolver":"assets/install-myth.webp","Anti-Christ Detector":"assets/install-anti-christ.webp","Democracy Ruler":"assets/install-democracy.webp","Capitalism Stack":"assets/install-capitalism.webp","Communism Check":"assets/install-communism.webp","Aletheia":"assets/install-aletheia.webp"}
idx=names.index(st.session_state.overlay)
st.image(covers[st.session_state.overlay],use_container_width=True)
c1,c2,c3=st.columns([1,2,1])
if c1.button("◀ Prev"): st.session_state.overlay=names[(idx-1)%len(names)]; st.rerun()
c2.markdown(f"<center>{idx+1} / {len(names)} · swipe / click next</center>",unsafe_allow_html=True)
if c3.button("Next ▶"): st.session_state.overlay=names[(idx+1)%len(names)]; st.rerun()
o=OVERLAYS[st.session_state.overlay]
st.subheader(f"{st.session_state.overlay} — {o['tagline']}")
st.write("**Definition:** "+", ".join(o["definition"]))
st.write("**Inverse = flag:** "+", ".join(o["inverse"]))
st.write("**How:** "+" → ".join(o["how"]))
text=st.text_area("Claim / statement",value=o["example"],height=120)
if st.button("Measure",type="primary"):
    r=check(text,o)
    st.markdown("### Output card")
    st.write("**Flag:**",", ".join(r["flags"]) or "none")
    st.write("**Deviation / inverse hits:**",", ".join(r["inverse_hits"]) or "none found — add receipts")
    st.write("**Receipts:**")
    rows,_=fetch_table(st.secrets,"receipts",100); recs=[{"match_tier":"db","name":r.get("subject_name"),"date":r.get("spoken_at"),"claim":r.get("claim"),"source":"","locator":"","quote_status":r.get("quote_status"),"claim_status":r.get("claim_status"),"human_decision":r.get("human_decision"),"url":""} for r in rows if r.get("claim") and r["claim"].lower() in text.lower()] or find(text)
    for rec in recs: st.write(rec.get("match_tier"),rec.get("name"),rec.get("date"),rec.get("claim"),rec.get("source"),rec.get("locator"),rec.get("quote_status"),rec.get("claim_status"),rec.get("human_decision"),rec.get("url"))
    st.write("No receipt found does not mean true or false. Add receipt: dated source, words, policy, effects")
    st.success("HUMAN DECIDES — never auto-approve")
st.caption(db_status(st.secrets)[1])
st.image('assets/crest-banner.webp',use_container_width=True)
