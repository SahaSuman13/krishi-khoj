"""Krishi Khoj: find the expert answer a farmer needs, whatever language it was written in."""

from __future__ import annotations

import sys
from pathlib import Path

import html as _html
import os

# Interactive use: fail within seconds if the embedding service is down.
os.environ.setdefault("PARAM_RETRIES", "3")
os.environ.setdefault("PARAM_DEADLINE", "30")  # an advisor waits at most ~30 s, then gets a clear error
os.environ.setdefault("PARAM_TIMEOUT", "20")
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "src" / "app"))

from krishi_khoj import embed  # noqa: E402
from krishi_khoj.data import SCRIPT_NAMES  # noqa: E402
from krishi_khoj.engine import Engine  # noqa: E402

st.set_page_config(page_title="Krishi Khoj", page_icon="🌾", layout="wide")

from presets import PRESETS  # noqa: E402


@st.cache_resource
def engine() -> Engine:
    return Engine(ROOT / "data" / "index")


import re as _re
from datetime import date as _date

# Molecules a reviewer asked us to flag for checking. We do not assert their legal status:
# the notice only asks the advisor to confirm current registration before repeating advice.
from krishi_khoj.safety import pesticides_to_check, status as pest_status  # noqa: E402
from krishi_khoj.data import live_request  # noqa: E402


def _esc(text) -> str:
    """Record text is untrusted: escape it before any HTML rendering."""
    return _html.escape(str(text))


def match_label(score: float) -> str:
    # Two bands from the calibration questions: at or above "high_match" the top result had the
    # right crop and query type at least 45% of the time; below it, treat results as related only.
    high = eng.settings.get("high_match")
    cut = eng.settings.get("abstain_below")
    if high is not None and score >= high:
        return "Close match"
    return "Related: check it fits" if cut is None or score >= cut else "Weak"

def pesticide_notes(text: str) -> list[str]:
    """One note per status, from the official PPQS list (31.03.2024); see krishi_khoj.safety."""
    chems = pesticides_to_check(text)
    banned = [c for c in chems if pest_status(c) == "banned"]
    restricted = [f"{c} ({pest_status(c)[12:]})" for c in chems if pest_status(c).startswith("restricted")]
    other = [c for c in chems if pest_status(c) == "check"]
    out = []
    if banned:
        out.append(f"⛔ Names **{', '.join(banned)}**: banned in India (PPQS list, 31 Mar 2024). Do not advise it.")
    if restricted:
        out.append(f"⚠️ Names **{'; '.join(restricted)}**: restricted use (PPQS list, 31 Mar 2024).")
    if other:
        out.append(f"⚠️ Names **{', '.join(other)}**: confirm current registration for this crop (CIB&RC) before advising.")
    return out


def record_notes(r) -> list[str]:
    """The same age and pesticide checks for every record shown, whatever its role on the page."""
    year = str(r.get("CreatedOn", ""))[:4]
    age = _date.today().year - int(year) if year.isdigit() else None
    notes = [f"🕒 Given {age} years ago: check it still applies."] if age is not None and age >= 5 else []
    return notes + pesticide_notes(r["KccAns"])


def card(hit, i: int, reader_script: str | None = None) -> None:
    r = hit.row
    with st.container(border=True):
        top = st.columns([6, 2])
        top[0].markdown(f"**{i}. {r['QueryText']}**")
        top[1].markdown(
            f"<div style='text-align:right'><b>{match_label(hit.score)}</b><br>"
            f"<small title='Cosine similarity of Param 2 vectors. It measures closeness in meaning, not correctness.'>similarity {hit.score:.2f}</small></div>",
            unsafe_allow_html=True,
        )
        st.write(r["KccAns"])
        if reader_script and r["ans_script"] != reader_script:
            twin = eng.in_script(r["rid"], reader_script)
            if twin is not None:
                tr, ts = twin
                st.markdown(
                    f"<small>📖 <b>In {SCRIPT_NAMES.get(reader_script, reader_script)}</b>, the closest record you can read "
                    f"(similarity {ts:.2f}; a separate KCC record, not a translation): <i>{_esc(tr['QueryText'])}</i>: "
                    f"{_esc(tr['KccAns'])}</small>", unsafe_allow_html=True)
                for n in record_notes(tr):
                    st.markdown(f"<small>&nbsp;&nbsp;↳ {n}</small>", unsafe_allow_html=True)
        notes = record_notes(r)
        if len(r["KccAns"]) < 40:
            notes.append("Brief answer in the original record.")
        for n in notes:
            st.markdown(f"<small>{n}</small>", unsafe_allow_html=True)
        season = r.get("Season") if r.get("Season") not in ("", "NA", "0", None) else ""
        meta = [r.get("Crop"), r.get("DistrictName", "").title() if r.get("DistrictName") else "",
                r.get("StateName"), season, str(r.get("CreatedOn", ""))[:10],
                SCRIPT_NAMES.get(r["ans_script"], r["ans_script"])]
        line = " · ".join(m for m in meta if m)
        if hit.group_size > 1:
            line += f" · **{hit.group_size} near-identical records** grouped in this search"
        st.caption(line)
        if st.button("More like this", key=f"mlt-{r['rid']}-{i}"):
            st.session_state["mlt"] = r["rid"]
            st.session_state["mlt_q"] = st.session_state.get("q", "")


eng = engine()
st.title("🌾 Krishi Khoj")
st.markdown(
    "**For the Kisan Call Centre advisor on a call.** Ask a farming question in an Indian language (tested: 9 Indian languages, English, romanised Hindi and Hinglish). Krishi Khoj finds the expert answers "
    "Kisan Call Centre advisors have already given, **even when they were written in another language "
    "or script**. It never writes new text: every answer shown is a real KCC record."
)

tab_search, tab_topics, tab_eval, tab_how = st.tabs(["Search", "What farmers ask", "How well it works", "How it works"])

with tab_search:
    cols = st.columns(6)
    for i, (label, q) in enumerate(PRESETS):
        if cols[i % 6].button(label, use_container_width=True, key=f"p{i}"):
            st.session_state["q"] = q
    query = st.text_input("Farmer's question", key="q", placeholder="Type in any language…")
    if embed.BACKEND == "local":
        st.caption("Param 2 Embedding runs on this computer: type any question. The first one loads the model (20–40 s).")
    else:
        st.caption("The example buttons always work (stored vectors). To type new questions after the event API "
                   "closes, run Param 2 on this computer: see the README.")
    recs = eng.index.records
    f1, f2 = st.columns(2)
    state = f1.selectbox("State", [""] + sorted(recs["StateName"].dropna().unique().tolist()))
    crop = f2.selectbox("Crop", [""] + recs["Crop"].value_counts().head(150).index.tolist())
    if st.session_state.get("mlt_q") != query:
        st.session_state.pop("mlt", None)  # a new question clears the old "More like this"
    own_first = st.checkbox("Show answers written in my script first", value=True,
                            help="For a question in an Indian script: among the 15 closest past answers, those "
                                 "written in the same script come first. Each group stays in order of meaning. "
                                 "Answers naming a pesticide banned in India are always moved below the others.")
    if query:
        try:
            ans = eng.ask(query, 5, filters={"StateName": state, "Crop": crop}, prefer_script=own_first)
        except embed.OfflineMiss:
            st.warning("A new question needs Param 2 Embedding. Run it on this computer (no GPU needed): "
                       "`uv sync --extra local`, then start the app with PARAM_BACKEND=local (see README). "
                       "Or pick an example above.")
            st.stop()
        except RuntimeError as err:
            st.error("The Param 2 Embedding service did not answer, so this new question could not be searched. "
                     "Nothing was guessed. Try again, or pick an example above (served from stored vectors).")
            st.stop()
        st.caption(
            f"Question script: {SCRIPT_NAMES.get(ans.query_script, ans.query_script)} · "
            f"{ans.latency_ms:.0f} ms · Param 2 calls for this question: {ans.model_calls}"
            + (" (vector from cache)" if ans.from_cache else "")
        )
        rt = {k: v for k, v in ans.routing.items() if not k.startswith("_")}
        if not rt and not ans.result.abstained:
            st.caption("Route to: too few close past calls to suggest one.")
        if rt:
            c1, c2 = st.columns(2)
            for col, fld, label in ((c1, "QueryType", "Route to: query type"), (c2, "Crop", "Likely crop")):
                if fld in rt:
                    col.markdown(f"<small>{label}</small><br><b style='font-size:1.25rem'>{rt[fld][0]}</b><br>"
                                 f"<small>{rt[fld][1]:.0%} of the vote of the {ans.routing.get('_votes', '')} closest past calls (a suggestion, not a diagnosis)</small>",
                                 unsafe_allow_html=True)
        if live_request(query):
            st.warning("This asks for live or personal information (today's weather or price, or the farmer's own "
                       "payment, claim or application). Past KCC answers cannot check that: at most they explain the "
                       "general procedure. Send the farmer to the live source (IMD weather, the mandi, the PM-Kisan "
                       "portal, the bank or the insurer).")
        if rt and "Crop" in rt and ans.result.hits and ans.result.hits[0].row["Crop"] != rt["Crop"][0]:
            st.warning(f"Check the crop: the first card is about **{ans.result.hits[0].row['Crop']}**, but most close "
                       f"past calls are about **{rt['Crop'][0]}**. Confirm the crop with the farmer and set the Crop "
                       "filter above to search within it.")
        if ans.result.abstained:
            cut = eng.settings.get("abstain_below") or 0
            why = (f"Best match score {ans.result.top_score:.2f} is below the threshold measured on held-out data."
                   if ans.result.top_score < cut else
                   f"Only a few past records are close (fewer than {eng.settings.get('min_support', 0)} clear the threshold), "
                   "so one close record is not enough evidence.")
            st.info(f"No reliable past answer for this question. {why} Route it to a subject expert.")
        for i, h in enumerate(ans.result.hits, 1):
            card(h, i, ans.query_script)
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
        for t in _json.loads(tp.read_text(encoding="utf-8")):
            with st.expander(f"{t['name'].strip().capitalize()}  ·  {t['size']} records"):
                st.write("Crops:", ", ".join(f"{k} ({v})" for k, v in t["top_crops"].items() if k))
                st.write("Query types:", ", ".join(f"{k} ({v})" for k, v in t["top_query_types"].items() if k))
                st.write("States:", ", ".join(f"{k} ({v})" for k, v in t["top_states"].items() if k))
                st.write("Answer scripts:", ", ".join(f"{SCRIPT_NAMES.get(k, k)} ({v})" for k, v in t["scripts"].items()))
    else:
        st.info("Topic map not built yet.")

with tab_eval:
    rep = ROOT / "evaluation" / "results" / "eval.md"
    st.markdown(rep.read_text(encoding="utf-8") if rep.exists() else "Evaluation report not built yet.")

with tab_how:
    m = eng.meta
    st.markdown(
        f"""
**Index:** {m['rows']:,} cleaned Kisan Call Centre records, embedded once with Param 2 Embedding
({m['dim']}-number vectors). Weather and market-price calls are removed because their answers expire.

**One model, listed openly.** The only model call is Param 2 Embedding, made from
`src/krishi_khoj/embed.py`: once per record when the index is built, and once per new question.
Questions already seen come from a local cache. Everything else is arithmetic on those vectors.

**Steps for each question:** embed the question → dot product with every stored record →
group near-identical answers (shown once, with how many near-identical records were grouped in this search) → stop and say
"no reliable answer" when the best match is too weak.
"""
    )

with st.sidebar:
    st.metric("Param 2 calls since the app started", embed.calls_made)
    st.caption("Model: Param 2 Embedding (BharatGen). No other model runs in this app.")
    st.caption("Data: Kisan Call Centre transcripts, Ministry of Agriculture & Farmers Welfare, "
               "via data.gov.in, under the Government Open Data License – India.")
