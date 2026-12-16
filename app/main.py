"""Kisan Setu: find the expert answer a farmer needs, whatever language it was written in."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from kisan_setu import embed  # noqa: E402
from kisan_setu.data import SCRIPT_NAMES  # noqa: E402
from kisan_setu.engine import Engine  # noqa: E402

st.set_page_config(page_title="Kisan Setu", page_icon="🌾", layout="wide")

# Example questions typed by the team, in several scripts. They are inputs, not results.
PRESETS = [
    ("मराठी", "सोयाबीनची पाने पिवळी का होतात?"),
    ("हिन्दी", "गेहूं में दीमक का नियंत्रण कैसे करें?"),
    ("தமிழ்", "நெல்லில் தண்டு துளைப்பான் கட்டுப்பாடு எப்படி?"),
    ("ગુજરાતી", "કપાસમાં ગુલાબી ઈયળનું નિયંત્રણ કેવી રીતે કરવું?"),
    ("ਪੰਜਾਬੀ", "ਕਣਕ ਵਿੱਚ ਪੀਲੀ ਕੁੰਗੀ ਦੀ ਰੋਕਥਾਮ ਕਿਵੇਂ ਕਰੀਏ?"),
    ("తెలుగు", "మిరపలో తామర పురుగు నివారణ ఎలా?"),
    ("বাংলা", "ধানের পাতা পোড়া রোগের প্রতিকার কী?"),
    ("Hinglish", "PM Kisan ka paisa nahi aaya, status kaise check kare"),
    ("Romanised", "gehu me patta peela ho raha hai kya dale"),
    ("English", "how to control fruit borer in tomato"),
]


@st.cache_resource
def engine() -> Engine:
    return Engine(ROOT / "data" / "index")


def card(hit, i: int) -> None:
    r = hit.row
    with st.container(border=True):
        top = st.columns([6, 2])
        top[0].markdown(f"**{i}. {r['QueryText']}**")
        top[1].markdown(
            f"<div style='text-align:right'>match <b>{hit.score:.2f}</b></div>",
            unsafe_allow_html=True,
        )
        st.write(r["KccAns"])
        meta = [r.get("Crop"), r.get("StateName"), r.get("Season"), str(r.get("CreatedOn", ""))[:10],
                SCRIPT_NAMES.get(r["ans_script"], r["ans_script"])]
        line = " · ".join(m for m in meta if m)
        if hit.group_size > 1:
            line += f" · **asked {hit.group_size} times** in our sample"
        st.caption(line)
        if st.button("More like this", key=f"mlt-{r['rid']}-{i}"):
            st.session_state["mlt"] = r["rid"]


eng = engine()
st.title("🌾 Kisan Setu")
st.markdown(
    "Ask a farming question in any Indian language. Kisan Setu finds the expert answers "
    "Kisan Call Centre advisors have already given, **even when they were written in another language "
    "or script**. It never writes new text: every answer shown is a real KCC record."
)

tab_search, tab_topics, tab_eval, tab_how = st.tabs(["Search", "What farmers ask", "How well it works", "How it works"])

with tab_search:
    cols = st.columns(5)
    for i, (label, q) in enumerate(PRESETS):
        if cols[i % 5].button(label, use_container_width=True, key=f"p{i}"):
            st.session_state["q"] = q
    query = st.text_input("Farmer's question", key="q", placeholder="Type in any language…")
    recs = eng.index.records
    f1, f2, f3 = st.columns(3)
    state = f1.selectbox("State", [""] + sorted(recs["StateName"].dropna().unique().tolist()))
    crop = f2.selectbox("Crop", [""] + recs["Crop"].value_counts().head(150).index.tolist())
    centre = f3.toggle("Script-bias correction", value=eng.settings["centre"],
                       help="Removes each script's average direction before matching. Measured in the evaluation tab.")
    if query:
        try:
            ans = eng.ask(query, 5, filters={"StateName": state, "Crop": crop}, centre=centre)
        except embed.OfflineMiss:
            st.warning("Live search needs the Param 2 API, which closed after the event. "
                       "Pick one of the example questions above.")
            st.stop()
        st.caption(
            f"Question script: {SCRIPT_NAMES.get(ans.query_script, ans.query_script)} · "
            f"{ans.latency_ms:.0f} ms · Param 2 calls for this question: {ans.model_calls}"
            + (" (vector from cache)" if ans.from_cache else "")
        )
        rt = ans.routing
        if rt:
            c1, c2 = st.columns(2)
            for col, fld, label in ((c1, "QueryType", "Route to: query type"), (c2, "Crop", "Likely crop")):
                if fld in rt:
                    col.markdown(f"<small>{label}</small><br><b style='font-size:1.25rem'>{rt[fld][0]}</b><br>"
                                 f"<small>{rt[fld][1]:.0%} of the 15 nearest records agree</small>",
                                 unsafe_allow_html=True)
        if ans.result.abstained:
            st.info("No reliable past answer for this question. Best match score "
                    f"{ans.result.top_score:.2f} is below the threshold measured on held-out data. "
                    "Route it to a subject expert.")
        for i, h in enumerate(ans.result.hits, 1):
            card(h, i)
    if st.session_state.get("mlt"):
        st.divider()
        st.subheader("More like this")
        st.caption("Uses stored vectors only: no model call.")
        for i, h in enumerate(eng.more_like_this(st.session_state["mlt"]).hits, 1):
            card(h, 100 + i)

with tab_topics:
    import json as _json
    tp = ROOT / "data" / "index" / "topics.json"
    if tp.exists():
        st.caption("The archive grouped by meaning, from stored vectors (no model call). Each topic is named "
                   "by its most central real KCC record.")
        for t in _json.loads(tp.read_text(encoding="utf-8"))[:25]:
            with st.expander(f"{t['name']}  ·  {t['size']} records"):
                st.write("Crops:", ", ".join(f"{k} ({v})" for k, v in t["top_crops"].items() if k))
                st.write("Query types:", ", ".join(f"{k} ({v})" for k, v in t["top_query_types"].items() if k))
                st.write("States:", ", ".join(f"{k} ({v})" for k, v in t["top_states"].items() if k))
                st.write("Answer scripts:", ", ".join(f"{SCRIPT_NAMES.get(k, k)} ({v})" for k, v in t["scripts"].items()))
    else:
        st.info("Topic map not built yet.")

with tab_eval:
    rep = ROOT / "reports" / "eval.md"
    st.markdown(rep.read_text(encoding="utf-8") if rep.exists() else "Evaluation report not built yet.")

with tab_how:
    m = eng.meta
    st.markdown(
        f"""
**Index:** {m['rows']:,} cleaned Kisan Call Centre records, embedded once with Param 2 Embedding
({m['dim']}-number vectors). Weather and market-price calls are removed because their answers expire.

**One model, listed openly.** The only model call is Param 2 Embedding, made from
`src/kisan_setu/embed.py`: once per record when the index is built, and once per new question.
Questions already seen come from a local cache. Everything else is arithmetic on those vectors.

**Steps for each question:** embed the question → dot product with every stored record →
group near-identical answers (shown once, with how often they were asked) → stop and say
"no reliable answer" when the best match is too weak.
"""
    )

with st.sidebar:
    st.metric("Param 2 calls this session", embed.calls_made)
    st.caption("Model: Param 2 Embedding (BharatGen). No other model runs in this app.")
    st.caption("Data: Kisan Call Centre transcripts, Ministry of Agriculture & Farmers Welfare, "
               "via data.gov.in, under the Government Open Data License – India.")
