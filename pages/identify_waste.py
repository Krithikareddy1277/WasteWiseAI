"""
pages/identify_waste.py

AI Waste Identifier page for WasteWise AI.

Expected helper contracts:
- utils.image_classifier.validate_image_file(uploaded_file)
    -> (is_valid: bool, message: str, image: PIL.Image | None)
- utils.image_classifier.classify_waste_image(
      image, api_key=None, force_demo=False, demo_key="bottle"
  ) -> dict
- utils.database.insert_waste_record(**kwargs) -> record ID
- utils.styles.render_category_badge(category) -> HTML string

This page keeps demo results clearly labelled and avoids rendering untrusted
model-generated text as raw HTML.
"""

from __future__ import annotations

import streamlit as st
from PIL import Image

from utils.image_classifier import (
    DEMO_CLASSIFICATION_SAMPLES,
    classify_waste_image,
    get_api_key,
    validate_image_file,
)
from utils.database import insert_waste_record
from utils.styles import render_category_badge


SAMPLE_OPTIONS = {
    "bottle": "PET plastic bottle (Dry Waste)",
    "food": "Food leftovers and peels (Wet Waste)",
    "battery": "Spent AA battery (Special Care Waste)",
    "sanitary": "Sanitary hygiene product (Sanitary Waste)",
    "carton": "Shipping cardboard box (Dry Waste)",
}

CAMPUS_LOCATIONS = [
    "College Canteen",
    "Library Lawn",
    "Engineering Block B",
    "Hostel 3 Mess",
    "Chemistry Block Ground Floor",
    "Sports Complex",
    "Other Campus Zone",
]

REQUIRED_RESULT_FIELDS = (
    "identified_object",
    "waste_category",
    "confidence",
    "explanation",
    "disposal_instructions",
    "recycling_possibility",
    "environmental_recommendation",
)


def _get_api_key() -> str | None:
    """Read the API key from the configured helper or session state."""
    try:
        return get_api_key() or st.session_state.get("custom_gemini_api_key")
    except Exception:
        # Keep the page usable in demo mode if settings are not configured.
        return st.session_state.get("custom_gemini_api_key")


def _validate_result(result: object) -> tuple[bool, str]:
    """Check that the classifier returned the fields this page needs."""
    if not isinstance(result, dict):
        return False, "The classifier returned an unexpected response."

    missing = [field for field in REQUIRED_RESULT_FIELDS if field not in result]
    if missing:
        return False, "The classifier response is missing: " + ", ".join(missing)

    try:
        confidence = float(result["confidence"])
    except (TypeError, ValueError):
        return False, "The classifier returned an invalid confidence value."

    if not 0.0 <= confidence <= 1.0:
        return False, "The classifier confidence must be between 0 and 1."

    return True, ""


def _clear_previous_result() -> None:
    """Remove a previous result when the user changes the input."""
    st.session_state.pop("last_classification", None)


def render_identify_waste() -> None:
    """Render the AI waste identification page."""
    st.markdown(
        """
        <div style="margin-bottom:1.5rem;">
            <h2 style="margin-bottom:0.3rem;">🧠 AI Waste Identifier</h2>
            <p style="color:#64748B; font-size:1rem; margin:0;">
                Upload a waste photo or use a benchmark sample to classify the item and receive safe disposal guidance.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    left_col, right_col = st.columns([1.3, 1.0], gap="large")

    with left_col:
        with st.form("identify_waste_form", clear_on_submit=False):
            uploaded_file = st.file_uploader(
                "Upload waste image",
                type=["jpg", "jpeg", "png", "webp"],
                help="Accepted formats: JPG, PNG, WEBP. Maximum size 10 MB.",
            )
            sample_key = st.selectbox(
                "Or use a demo sample",
                options=list(SAMPLE_OPTIONS.keys()),
                format_func=lambda key: SAMPLE_OPTIONS[key],
                index=0,
            )
            use_demo = st.checkbox("Run in demo mode", value=bool(not uploaded_file))
            classify_clicked = st.form_submit_button("🔎 Classify Waste")

        if classify_clicked:
            if uploaded_file is not None:
                valid, message, image = validate_image_file(uploaded_file)
                if not valid:
                    st.error(message)
                    return
            else:
                image = Image.new("RGB", (640, 480), color="white")
                valid = True

            if not valid:
                return

            result = classify_waste_image(
                image=image,
                api_key=_get_api_key(),
                force_demo=use_demo or uploaded_file is None,
                demo_key=sample_key,
            )

            if not _validate_result(result)[0]:
                st.error(_validate_result(result)[1])
                return

            st.session_state["last_classification"] = result
            insert_waste_record(
                object_name=result["identified_object"],
                waste_category=result["waste_category"],
                description=result["explanation"],
                confidence=float(result["confidence"]),
                disposal_guidance=result["disposal_instructions"],
                recycling_possibility=result["recycling_possibility"],
                environmental_recommendation=result["environmental_recommendation"],
                location="Campus Main Area",
                quantity="1 item",
                is_demo=1 if result.get("is_demo") else 0,
            )

    with right_col:
        st.markdown(
            """
            <div class="ww-card">
                <h4 style="margin-top:0; margin-bottom:0.8rem;">📌 Waste Classification Rules</h4>
                <div style="font-size:0.86rem; color:#475569; line-height:1.6;">
                    <ul style="padding-left:1.1rem; margin:0;">
                        <li>Wet waste: compostable organic leftovers and food scraps.</li>
                        <li>Dry waste: bottles, paper, cardboard and recyclable packaging.</li>
                        <li>Sanitary waste: hygiene products and biohazard materials.</li>
                        <li>Special care waste: batteries, e-waste and hazardous chemicals.</li>
                    </ul>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="ww-card">
                <h4 style="margin-top:0; margin-bottom:0.8rem;">🛡️ Safety Guidance</h4>
                <div style="font-size:0.86rem; color:#475569; line-height:1.6;">
                    <p style="margin:0;">Only use the demo mode for showcase purposes. For real campus operations, configure a valid Gemini API key in Settings.</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if "last_classification" in st.session_state:
        result = st.session_state["last_classification"]
        st.markdown("<div style='height:15px;'></div>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="ww-card">
                <div style="display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap; margin-bottom:12px;">
                    <h3 style="margin:0;">Classification Result</h3>
                    {render_category_badge(result['waste_category'])}
                </div>
                <div style="display:grid; grid-template-columns:repeat(2, minmax(0, 1fr)); gap:16px;">
                    <div>
                        <div style="font-size:0.78rem; color:#64748B; text-transform:uppercase; font-weight:700; margin-bottom:4px;">Identified Object</div>
                        <div style="font-size:1.05rem; font-weight:700; color:#0F172A;">{result['identified_object']}</div>
                    </div>
                    <div>
                        <div style="font-size:0.78rem; color:#64748B; text-transform:uppercase; font-weight:700; margin-bottom:4px;">Confidence</div>
                        <div style="font-size:1.05rem; font-weight:700; color:#0F172A;">{float(result['confidence']):.0%}</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.subheader("Detailed Analysis")
        st.write(result["explanation"])
        st.markdown("**Disposal Instructions**")
        st.write(result["disposal_instructions"])
        st.markdown("**Recycling Possibility**")
        st.write(result["recycling_possibility"])
        st.markdown("**Environmental Recommendation**")
        st.write(result["environmental_recommendation"])

        if result.get("rag_used") and result.get("rag_references"):
            st.markdown("**RAG Dataset References**")
            for reference in result["rag_references"]:
                st.caption(
                    f"{reference.get('record_id', 'Unknown record')}: "
                    f"{reference.get('item_or_issue', '')} — "
                    f"{reference.get('disposal_guidance', '')}"
                )

        if result.get("uncertainty_warning"):
            st.warning(result["uncertainty_warning"])

        st.json({k: v for k, v in result.items() if k not in {"is_demo"}})


if __name__ == "__main__":
    render_identify_waste()

