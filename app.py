import html
import streamlit as st
from overlays import OVERLAYS
from skeleton_motor import check
from receipts import find
from db import db_status,fetch_table
st.set_page_config(page_title="Overlay System Chat",page_icon="🧶",layout="centered")
st.markdown("""<style>.stApp{background:radial-gradient(circle at top,#5a0f18,#1a0508 60%);color:#f3e9d2}h1,h2,h3{color:#d4af37 !important}.stButton>button{background:#7a1220;color:#f3e9d2;border:1px solid #c9a227;border-radius:12px}.stTextArea textarea{background:#2a0a0e;color:#f3e9d2;border:1px solid #c9a227}.stMarkdown p{text-align:center !important}.output-card{border:2px solid #c9a227;background:linear-gradient(160deg,rgba(90,15,24,.94),rgba(26,5,8,.97));border-radius:16px;padding:0 0 10px;margin:14px 0;overflow:hidden;box-shadow:0 0 0 1px rgba(212,175,55,.25),0 10px 28px rgba(0,0,0,.45)}.output-card div{text-align:left}.card-head{background:linear-gradient(90deg,#5a0f18,#7a1220,#5a0f18);border-bottom:2px solid #c9a227;padding:14px 16px}.output-card .card-head,.output-card .card-head div{text-align:center}.card-head .card-title{color:#d4af37;font-size:1.35rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase}.card-head .card-tagline{color:#f3e9d2;opacity:.92}.card-row{display:flex;gap:10px;align-items:flex-start;padding:10px 16px;border-bottom:1px solid rgba(201,162,39,.45)}.card-label{color:#d4af37;font-weight:700;letter-spacing:.06em;text-transform:uppercase;font-size:.82rem;min-width:92px;padding-top:3px}.deviation-row{background:linear-gradient(90deg,rgba(163,22,33,.85),rgba(90,15,24,.65))}.chip{display:inline-block;border:1px solid #c9a227;background:#7a1220;color:#f3e9d2;border-radius:999px;padding:2px 10px;margin:2px 4px 2px 0;font-size:.85rem}.chip-gold{background:#2a0a0e;color:#d4af37}.receipt-wrap{padding:10px 16px}.receipt-table{width:100%;border-collapse:collapse;font-size:.88rem}.receipt-table th{color:#d4af37;text-transform:uppercase;letter-spacing:.05em;font-size:.75rem;text-align:left;border-bottom:2px solid #c9a227;padding:6px}.receipt-table td{border-bottom:1px solid rgba(201,162,39,.35);padding:7px 6px;vertical-align:top;text-align:left}.receipt-table a{color:#d4af37}.human-decides{border-top:2px solid #d4af37;background:linear-gradient(90deg,#5a0f18,#7a1220);color:#f3e9d2;padding:12px 16px;font-weight:800;letter-spacing:.08em;margin-top:6px}.output-card .human-decides,.output-card .human-decides div{text-align:center}.human-decides .muted{font-weight:400;letter-spacing:normal}.muted{opacity:.85}.fixed-banner{position:sticky;bottom:0;margin-top:18px;padding:14px 16px;text-align:center;background:linear-gradient(180deg,#241a08,#0b0b10);border-top:2px solid gold;color:#f5e6b8;font-size:13px;letter-spacing:.04em}.myth-step,.detail-row{padding:12px 0;border-bottom:1px solid #3a2f14}.myth-step b,.detail-row b{display:block;color:gold;text-transform:uppercase;letter-spacing:.08em;font-size:12px;margin-bottom:6px}.output-card,.card-head,.card-row,.card-label,.myth-step,.detail-row,.receipt-wrap,.human-decides{text-align:center}.card-head,.card-row{justify-content:center}.receipt-wrap table{margin:0 auto;text-align:center}.receipt-wrap th,.receipt-wrap td{text-align:center}.title-banner{margin:10px 0;padding:14px 16px;text-align:center;background:linear-gradient(135deg,#7a1020,#b45309);border:1px solid gold;border-radius:14px;color:#f5e6b8}.title-banner b{display:block;color:gold;text-transform:uppercase;letter-spacing:.08em;margin-bottom:6px}</style>""",unsafe_allow_html=True)
st.image("assets/header-poster.webp",use_container_width=True)
st.subheader("Chat Receipts")
st.caption("Backbone + Skeleton = Overlay System · Keeping truth anchored while exploring.")

def _esc(value):
    return html.escape(str(value or "").strip(),quote=True)

def _norm(value):
    return " ".join(str(value or "").lower().split())

def _field(rec,*keys):
    """DB rows use subject_name/receipt_date/statement; local ledger uses name/date/claim."""
    for key in keys:
        if str(rec.get(key) or "").strip():
            return rec.get(key)
    return ""

def _dedupe_items(items):
    seen=set(); out=[]
    for item in items or []:
        label=str(item or "").strip(); key=_norm(label)
        if label and key not in seen:
            seen.add(key); out.append(label)
    return out

def _dedupe_receipts(records):
    """Drop repeats by id, or by normalized claimant+statement (catches the
    same receipt arriving from both the database and the local ledger)."""
    seen=set(); seen_ids=set(); out=[]
    for rec in records or []:
        if not isinstance(rec,dict):
            continue
        rid=_norm(rec.get("id"))
        claim=_norm(_field(rec,"statement","claim"))
        name=_norm(_field(rec,"subject_name","name"))
        key=(name,claim) if claim else (name,_norm(_field(rec,"receipt_date","date")),_norm(rec.get("source")),_norm(_field(rec,"source_url","url")),_norm(rec.get("locator")))
        if not any(key) or key in seen or (rid and rid in seen_ids):
            continue
        seen.add(key)
        if rid:
            seen_ids.add(rid)
        out.append(rec)
    return out

def _chips(items,empty,gold=False):
    items=_dedupe_items(items)
    if not items:
        return f'<span class="muted">{_esc(empty)}</span>'
    cls="chip chip-gold" if gold else "chip"
    return "".join(f'<span class="{cls}">{_esc(item)}</span>' for item in items)

def _receipt_row(rec):
    claimant=_esc(_field(rec,"subject_name","name") or "Unnamed")
    date=_esc(_field(rec,"receipt_date","date") or "—")
    statement=_esc(_field(rec,"statement","claim") or "—")
    verify=" · ".join(_esc(rec.get(k)) for k in ("verification_status","type","record_status","quote_status","claim_status","source","locator") if str(rec.get(k) or "").strip()) or "Unverified"
    url=str(_field(rec,"source_url","url") or "").strip()
    link=f' <a href="{_esc(url)}" target="_blank" rel="noopener noreferrer">Source ↗</a>' if url.startswith(("http://","https://")) else ""
    return f"<tr><td><strong>{claimant}</strong></td><td>{date}</td><td>{statement}</td><td>{verify}{link}</td></tr>"

names=list(OVERLAYS)
if "started" not in st.session_state:
 st.markdown("<center><h2>Welcome to the Overlay System</h2><p>Please pick your overlay</p></center>",unsafe_allow_html=True)
 cols=st.columns(3)
 for i,n in enumerate(names):
  if cols[i%3].button(n,use_container_width=True): st.session_state.overlay=n; st.session_state.started=True; st.rerun()
 st.image("assets/crest-banner.webp",use_container_width=True); st.stop()
if st.session_state.get("overlay") not in OVERLAYS: st.session_state.overlay="Aletheia"
covers={"Myth Resolver":"assets/install-myth.webp","Anti-Christ Detector":"assets/install-anti-christ.webp","Aletheia":"assets/install-aletheia.webp","Crown & Cross":"assets/install-crown-cross.webp","Pale Horse Protocol":"assets/install-pale-horse.webp","False Shepherd Filter":"assets/install-false-shepherd.webp","Democracy Ruler":"assets/install-democracy.webp","Capitalism Stack":"assets/install-capitalism.webp","Communism Check":"assets/install-communism.webp"}
idx=names.index(st.session_state.overlay)
st.image(covers.get(st.session_state.overlay, covers["Aletheia"]),use_container_width=True)
c1,c2,c3=st.columns([1,2,1])
if c1.button("◀ Prev"): st.session_state.overlay=names[(idx-1)%len(names)]; st.rerun()
c2.markdown(f"<center>{idx+1} / {len(names)} · swipe / click next</center>",unsafe_allow_html=True)
if c3.button("Next ▶"): st.session_state.overlay=names[(idx+1)%len(names)]; st.rerun()
o=OVERLAYS[st.session_state.overlay]
st.subheader(f"{st.session_state.overlay} — {o['tagline']}")
st.markdown(f'<div class="title-banner"><b>Definition:</b>{_esc(", ".join(o["definition"]))}</div>',unsafe_allow_html=True)
st.markdown(f'<div class="title-banner"><b>Inverse = flag:</b>{_esc(", ".join(o["inverse"]))}</div>',unsafe_allow_html=True)
st.markdown(f'<div class="title-banner"><b>How:</b>{_esc(" → ".join(o["how"]))}</div>',unsafe_allow_html=True)
text=st.text_area("Claim / statement",value=o["example"],height=120)
if st.button("Measure",use_container_width=True):
    result=check(text,o)
    rows,err=fetch_table(st.secrets,"receipts",100)
    db_recs=[row for row in rows if _norm(_field(row,"subject_name","name")) and _norm(_field(row,"subject_name","name")) in _norm(text)] if rows else []
    raw_recs=db_recs+find(text)
    recs=_dedupe_receipts(raw_recs)
    removed=len(raw_recs)-len(recs)
    dupe_note=f' <span class="muted">({removed} duplicate{"s" if removed!=1 else ""} removed)</span>' if removed>0 else ""
    if recs:
        receipts_html=('<table class="receipt-table"><thead><tr><th>Claimant</th><th>Date</th><th>Statement</th><th>Verification</th></tr></thead><tbody>' + "".join(_receipt_row(rec) for rec in recs) + "</tbody></table>")
    else:
        receipts_html='<div class="muted">No matching receipt in the ledger. This does not prove the claim is false — add receipts to anchor it.</div>'
    card=(
        '<div class="output-card">'
        f'<div class="card-head"><div class="card-title">🛡️ {_esc(st.session_state.overlay)}</div><div class="card-tagline">{_esc(o.get("tagline"))}</div></div>'
        f'<div class="detail-row"><b>Definition</b>{_esc(", ".join(o["definition"]))}</div>' f'<div class="detail-row"><b>Inverse = flag</b>{_esc(", ".join(o["inverse"]))}</div>' f'<div class="detail-row"><b>How</b>{_esc(" → ".join(o["how"]))}</div>' f'<div class="card-row"><div class="card-label">🚩 Flag</div><div>{_chips(result.get("flags"),"No flags raised")}</div></div>'
        f'<div class="card-row deviation-row"><div class="card-label">📐 Deviation</div><div>{_chips(result.get("inverse_hits"),"No deviation terms detected",gold=True)}</div></div>'
        f'<div class="receipt-wrap"><div class="card-label">🧾 Receipts ({len(recs)}){dupe_note}</div>{receipts_html}</div>'
        '<div class="human-decides">⚖️ HUMAN DECIDES<div class="muted">The system flags and shows receipts — the human makes the final call.</div></div>'
        '</div>'
    )
    card=('<div class="output-card">' f'<div class="card-head"><div class="card-title">🛡️{_esc(st.session_state.overlay)}</div><div class="verdict">HUMAN DECIDES</div></div>' f'<div class="myth-step"><b>Myth</b>{_esc(text)}</div>' f'<div class="myth-step"><b>Pattern</b>{_esc(", ".join(o["definition"]))}</div>' f'<div class="myth-step"><b>Charge</b>{_chips(result.get("inverse_hits"),"No deviation terms detected",gold=True)}</div>' '<div class="myth-step"><b>What remains</b>Many worlds, Jesus anchor.</div>' f'<div class="detail-row"><b>Definition</b>{_esc(", ".join(o["definition"]))}</div>' f'<div class="detail-row"><b>Inverse = flag</b>{_esc(", ".join(o["inverse"]))}</div>' f'<div class="detail-row"><b>How</b>{_esc(" → ".join(o["how"]))}</div>' '<div class="myth-step"><b>Proven / Proposed / Open</b>Proven: receipts below. Proposed: pattern match. Open: what the human decides.</div>' f'<div class="myth-step"><b>Flags</b>{_chips(result.get("flags"),"No flags raised")}</div>' f'<div class="receipt-wrap"><div class="card-label">🧾 Receipts ({len(recs)}){dupe_note}</div>{receipts_html}</div>' '<div class="human-decides">⚖️ HUMAN DECIDES<div class="muted">Pattern, not proof. The system flags and shows receipts — the human makes the final call.</div></div>' '</div>') if st.session_state.overlay=="Myth Resolver" else card;st.markdown(card,unsafe_allow_html=True)
st.markdown(f'<div class="fixed-banner">{_esc(db_status(st.secrets)[1])}'+('<br>Pattern, not proof. Many worlds, Jesus anchor.' if st.session_state.overlay=="Myth Resolver" else '')+'</div>',unsafe_allow_html=True)
st.image("assets/crest-banner.webp",use_container_width=True)
