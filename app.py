"""ResumeLens — analyze resume section structure with transparent labels."""
import hashlib
import json
import pandas as pd
import streamlit as st
from classifier import HEADINGS, LABELS, MAX_TEXT, ResumeSectionClassifier, to_markdown
from documents import extract_document

st.set_page_config(page_title="ResumeLens | Section Classifier",page_icon="📄",layout="wide",initial_sidebar_state="collapsed")
st.markdown("""
<style>
.stApp{background:radial-gradient(ellipse at 90% 0%,#273553,transparent 48%),#111827}
.block-container{max-width:1280px;padding-top:2.5rem;padding-bottom:3rem}
.hero{border:1px solid #364d6a;background:linear-gradient(120deg,#1c3552,#25314a 64%,#343a58);padding:30px 36px;border-radius:22px;margin-bottom:22px}
.hero h1{font-size:clamp(2.3rem,4.5vw,3.7rem);line-height:1.05;color:#f4f8ff;margin:7px 0 13px}
.hero p{color:#d4dceb;max-width:730px;line-height:1.55;font-size:1.04rem;margin:0}
.eyebrow{color:#b4e4bd;font-size:.78rem;font-weight:750;text-transform:uppercase;letter-spacing:.12em}
[data-testid="stMetricValue"]{color:#b4e4bd}
[data-testid="stVerticalBlockBorderWrapper"]{border-color:#3b4a66!important}
button[kind="primary"]{color:#111827!important;font-weight:750}
</style>
<div class="hero"><div class="eyebrow">ResumeLens · Document structure</div><h1>Make sense of a resume.</h1>
<p>Detect resume sections, review heading suggestions, correct labels, and export structured information from PDF, Word or plain text.</p></div>
""",unsafe_allow_html=True)
SAMPLE = """Jordan Morgan
jordan@example.com

PROFESSIONAL SUMMARY
Software developer focused on accessible web applications and data tools.

TECHNICAL SKILLS
Python, JavaScript, SQL, React, Git

EDUCATION
MCA — Example University
2023 – 2025

WORK EXPERIENCE
Software Developer Intern — Example Studio
Built a responsive dashboard and tested API integrations.

PROJECTS
Movie Discovery: TF-IDF recommendation system
Document Explorer: text extraction and classification

CERTIFICATIONS
Cloud Fundamentals — Example Academy

LANGUAGES
English, Hindi
"""


@st.cache_resource(show_spinner=False)
def load_classifier():
    return ResumeSectionClassifier()


with st.sidebar:
    st.header("How classification works")
    st.write("Exact heading aliases identify common sections. A character n-gram Linear SVM suggests similar headings conservatively.")
    st.caption("The original formatting-feature SVM notebook is preserved, but its training data isn't included in the repository. This independent demo uses handwritten heading examples. It is not an ATS or hiring score.")
    st.markdown("[Source and original notebook](https://github.com/Harshi115/Resume-Section-Classifier)")

left,right=st.columns([1.05,1.5],gap="large")
with left:
    with st.container(border=True):
        st.subheader("1 · Choose a resume")
        source=st.radio("Input type",["Upload file","Paste text","Sample resume"], horizontal=True)
        content=""
        if source=="Upload file":
            upload=st.file_uploader("PDF, Word or text",type=["pdf","docx","txt"],help="Maximum 8 MB; PDF up to 12 pages, text-based documents only.")
            if upload is not None:
                try:
                    content=extract_document(upload.name,upload.getvalue())
                    st.success(f"Extracted {len(content.split()):,} words")
                    with st.expander("Preview extracted text"):
                        st.text(content[:MAX_TEXT])
                except ValueError as exc:
                    st.warning(str(exc))
                except Exception:
                    st.error("Could not read this document. Try another file or paste the text.")
        elif source=="Paste text":
            content=st.text_area("Resume text",height=300,placeholder="Paste a resume's text here…",max_chars=MAX_TEXT)
        else:
            content=SAMPLE
            st.caption("Fictional sample for testing. No real personal data.")
            with st.expander("Preview sample"):
                st.text(SAMPLE)
        if len(content)>MAX_TEXT:
            st.warning("This document exceeds the 100,000 character limit.")
        run=st.button("Classify sections",type="primary",use_container_width=True,disabled=not content.strip() or len(content)>MAX_TEXT)
        clear=st.button("Clear analysis", use_container_width=True)
    st.caption("Uploads are processed by the app server in memory. Avoid confidential resumes in a public demo.")

fingerprint=hashlib.sha256(content.encode()).hexdigest() if content else None
if st.session_state.get("document_hash")!=fingerprint:
    st.session_state.pop("classified",None)
    st.session_state.document_hash=fingerprint
if clear:
    st.session_state.pop("classified",None)
    st.session_state.analysis_version=st.session_state.get("analysis_version",0)+1
if run:
    with st.spinner("Detecting section headings…"):
        st.session_state.classified=load_classifier().classify(content)
        st.session_state.analysis_version=st.session_state.get("analysis_version",0)+1

with right:
    rows=st.session_state.get("classified")
    if rows is None:
        with st.container(border=True):
            st.subheader("2 · Review your sections")
            st.info("Upload a file, paste text or choose the sample, then select Classify sections.")
            st.write("Review heading labels, check the text and export structured sections.")
    elif not rows:
        st.info("No text sections detected.")
    else:
        st.subheader("2 · Review your sections")
        detected=[r for r in rows if r["section"]!="Unclassified"]
        first,second,third=st.columns(3)
        first.metric("Sections",len(detected))
        second.metric("Words",f"{len(content.split()):,}")
        third.metric("SVM suggestions",sum(r["method"].startswith("Suggested") for r in rows))
        st.caption("Review suggested sections carefully. Unclassified content is retained; no hiring or ATS rating is calculated.")
        overview,edit,export=st.tabs(["Section map","Review & edit","Export"])
        # Render the editor first so edits propagate to the other tab summaries and exports.
        with edit:
            frame=pd.DataFrame(rows)
            edited=st.data_editor(frame,hide_index=True,use_container_width=True,num_rows="fixed",key=f"edit-{fingerprint}-{st.session_state.analysis_version}",
                column_config={"section":st.column_config.SelectboxColumn("Section",options=LABELS,required=True),
                               "heading":st.column_config.TextColumn("Original heading",disabled=True),
                               "method":st.column_config.TextColumn("Detection method",disabled=True),
                               "content":st.column_config.TextColumn("Content",width="large"),
                               "start_line":st.column_config.NumberColumn("Start line",disabled=True)})
        reviewed=edited.fillna("").to_dict("records")
        with overview:
            counts=edited["section"].value_counts()
            st.bar_chart(counts,y_label="Section blocks",x_label="Category",color="#b4e4bd")
            for r in reviewed:
                with st.expander(str(r["section"])+" · "+str(r["heading"]),expanded=False):
                    st.caption(f"{r['method']} · line {r['start_line']}")
                    st.text(r["content"] or "(Empty section)")
            found=set(edited["section"])
            st.caption("Common categories not detected: "+(", ".join(x for x in ["Summary","Skills","Experience","Education","Projects"] if x not in found) or "None."))
        with export:
            st.write("Download reviewed section labels and text.")
            st.download_button("JSON · Structured sections",json.dumps(reviewed,ensure_ascii=False,indent=2),"resume-sections.json","application/json",use_container_width=True)
            st.download_button("CSV · Section table",edited.to_csv(index=False),"resume-sections.csv","text/csv",use_container_width=True)
            st.download_button("Markdown · Readable outline",to_markdown(reviewed),"resume-outline.md","text/markdown",use_container_width=True)

st.divider()
st.caption("ResumeLens · Python, Streamlit, scikit-learn, pypdf and python-docx · Educational structure classifier")
