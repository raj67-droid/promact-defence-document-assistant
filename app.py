
import streamlit as st

from src.safety import check_scope
from src.acronyms import find_acronyms, resolve_acronym
from src.pdf_utils import extract_pdf_bytes
from src.summarizer import extractive_summary
from src.model import LocalQwen


st.set_page_config(
    page_title="Defence Document Assistant",
    page_icon="📄",
    layout="wide"
)

st.title("Defence Document Assistant")
st.caption(
    "Local inference using a fine-tuned Qwen model. "
    "The base model may need to be downloaded on first use."
)

st.warning(
    "Use only openly published, permitted documents. "
    "Do not upload classified, restricted, leaked, operational, "
    "or prohibited technical material."
)


@st.cache_resource
def load_qwen():
    return LocalQwen()


def create_summary(source, method):
    if method == "Fine-tuned Qwen + LoRA":
        with st.spinner("Loading model and generating summary on CPU..."):
            qwen = load_qwen()
            summary, truncated = qwen.summarize(source)

        st.subheader("Fine-tuned Qwen + LoRA summary")
        st.write(summary)

        if truncated:
            st.warning(
                "The input exceeded the model's 900-token input limit. "
                "Only the beginning of the passage was processed."
            )

        st.caption(
            "Generated using the Qwen2.5-0.5B base model and the trained "
            "LoRA adapter. Always verify the output against the source."
        )

    else:
        summary = extractive_summary(source, max_words=120)
        st.subheader("Extractive baseline summary")
        st.write(summary)
        st.caption(
            "This baseline selects sentences from the source rather than "
            "generating new text."
        )


tab1, tab2, tab3 = st.tabs([
    "PDF assistant",
    "Acronym resolver",
    "Summariser"
])


with tab1:
    uploaded = st.file_uploader(
        "Upload a permitted public PDF",
        type=["pdf"]
    )

    if uploaded:
        raw = uploaded.getvalue()
        ok, msg = check_scope(uploaded.name)

        if not ok:
            st.error(msg)
        else:
            try:
                extracted = extract_pdf_bytes(raw)
                ok, msg = check_scope(extracted)

                if not ok:
                    st.error(msg)
                else:
                    st.success("PDF text extracted locally.")
                    st.text_area(
                        "Extracted text",
                        extracted,
                        height=260
                    )

                    method = st.radio(
                        "Choose summarisation method",
                        [
                            "Fine-tuned Qwen + LoRA",
                            "Extractive baseline"
                        ],
                        key="pdf_method"
                    )

                    if st.button("Summarise this PDF"):
                        if not extracted.strip():
                            st.warning("No extractable text found.")
                        else:
                            try:
                                create_summary(extracted, method)
                            except Exception as e:
                                st.error(f"Summarisation failed: {e}")

                    st.subheader("Acronyms found")
                    found = find_acronyms(extracted)

                    if found:
                        for item in found:
                            st.write(
                                f"**{item['term']}** — "
                                f"{item.get('expansion') or item['meaning']} "
                                "(review required)"
                            )
                    else:
                        st.info("No glossary acronyms detected.")

            except Exception as e:
                st.error(f"Could not parse this PDF: {e}")


with tab2:
    sentence = st.text_area(
        "Enter a sentence from a permitted procurement/policy document"
    )

    term = st.text_input(
        "Acronym/term (e.g. AoN, GSQR, QR, ToT, IDDM, RFI, L1)"
    )

    if st.button("Resolve acronym"):
        ok, msg = check_scope(sentence + " " + term)

        if not ok:
            st.error(msg)
        elif not sentence.strip() or not term.strip():
            st.warning("Enter both a sentence and an acronym.")
        else:
            result = resolve_acronym(sentence, term)

            if result["status"] == "resolved":
                st.success(result["expansion"])
                st.write(result["meaning"])
                st.caption(result.get("source_note", ""))
                st.info(
                    "Human verification required against the source document."
                )
            else:
                st.warning(result["meaning"])


with tab3:
    source = st.text_area(
        "Paste a permitted public policy passage "
        "(short passages recommended for this prototype)",
        height=260
    )

    method = st.radio(
        "Choose summarisation method",
        [
            "Fine-tuned Qwen + LoRA",
            "Extractive baseline"
        ],
        key="text_method"
    )

    if st.button("Create summary"):
        ok, msg = check_scope(source)

        if not ok:
            st.error(msg)
        elif not source.strip():
            st.warning("Paste source text first.")
        else:
            try:
                create_summary(source, method)
            except Exception as e:
                st.error(f"Summarisation failed: {e}")
