import streamlit as st
from overlays import OVERLAYS
from skeleton_motor import check
st.set_page_config(page_title="Overlay System Chat",page_icon="🧶",layout="centered")
st.markdown("""<style>.stApp{background:#0b1220;color:#f3e9d2} .banner{border:1px solid #c9a227;padding:10px;text-align:center;border-radius:12px}</style>""",unsafe_allow_html=True)
st.title("OVERLAY SYSTEM CHAT")
st.caption("Backbone + Skeleton = Overlay System · Keeping truth anchored while exploring.")
if "overlay" not in st.session_state: st.session_state.overlay="Democracy Ruler"
cols=st.columns(3)
for i,name in enumerate(OVERLAYS):
    if cols[i%3].button(name,use_container_width=True): st.session_state.overlay=name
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
    st.write("**Receipts needed:** dated source, words, policy, effects")
    st.success("HUMAN DECIDES — never auto-approve")
st.markdown('<div class="banner">🛡️ Black stallion, red shield · VALOR HONOR LOVE AND INTEGRITY · CORTES VEGA</div>',unsafe_allow_html=True)
