"""
utils/image_classifier.py - Vision AI Classification Module
Uses Google Gemini Vision to classify waste into Wet, Dry, Sanitary, and Special Care.
Supports both the new google.genai SDK and google.generativeai, with robust JSON validation
and an explicit, clearly labeled demo mode fallback.
"""

import json
import os
import re
from typing import Dict, Any, Optional, Tuple
from PIL import Image
import io
from utils.rag import format_retrieved_context, retrieve_waste_references

# Valid Categories according to WasteWise AI specification
VALID_CATEGORIES = ["Wet Waste", "Dry Waste", "Sanitary Waste", "Special Care Waste"]

# Sample Demo Classification Library for Offline / Hackathon Demo Mode
DEMO_CLASSIFICATION_SAMPLES = {
    "bottle": {
        "identified_object": "PET Plastic Water Bottle",
        "waste_category": "Dry Waste",
        "confidence": 0.96,
        "explanation": "Clear Polyethylene Terephthalate (PET 1) disposable beverage bottle.",
        "disposal_instructions": "Rinse remaining liquid, flatten bottle to conserve bin volume, screw the cap back on, and deposit in the Blue Dry Waste bin.",
        "recycling_possibility": "High (PET Type 1 - Readily Recycled into Polyester Fiber / New Bottles)",
        "environmental_recommendation": "Switch to a refillable stainless steel flask or BPA-free tumbler to eliminate single-use plastics.",
        "uncertainty_warning": None,
        "is_demo": True
    },
    "food": {
        "identified_object": "Cooked Food Scraps & Fruit Peels",
        "waste_category": "Wet Waste",
        "confidence": 0.93,
        "explanation": "Biodegradable organic food leftovers, citrus peels, and vegetable trimming remnants.",
        "disposal_instructions": "Drain free liquids and place directly into the Green Organic / Wet Waste compost bin. Keep separate from plastic wrapping.",
        "recycling_possibility": "Compostable (Suitable for Campus Biogas Digestor or Vermicomposting)",
        "environmental_recommendation": "Encourage portion-size planning in cafeteria to prevent food surplus; route scraps to the campus organic farm.",
        "uncertainty_warning": None,
        "is_demo": True
    },
    "battery": {
        "identified_object": "Lithium-Ion / Alkaline AA Battery",
        "waste_category": "Special Care Waste",
        "confidence": 0.98,
        "explanation": "Electrochemical energy storage cell containing toxic heavy metals and reactive chemicals.",
        "disposal_instructions": "DANGER: Never place in general trash or incineration bins. Insulate terminals with tape and drop off at the Campus E-Waste Hazardous Depot.",
        "recycling_possibility": "Specialized Industrial Hydrometallurgical Recycling Only",
        "environmental_recommendation": "Adopt rechargeable NiMH or USB-C lithium batteries to reduce hazardous battery disposal volume by 90%.",
        "uncertainty_warning": None,
        "is_demo": True
    },
    "sanitary": {
        "identified_object": "Used Sanitary Hygiene Discard",
        "waste_category": "Sanitary Waste",
        "confidence": 0.94,
        "explanation": "Hygienic personal healthcare item requiring strict sanitary bio-containment.",
        "disposal_instructions": "Wrap securely in newspaper or a dedicated disposal pouch marked with a red symbol. Deposit strictly into the Red Sanitary Waste receptacle.",
        "recycling_possibility": "Non-Recyclable (Designated for High-Temperature Incineration)",
        "environmental_recommendation": "Consider eco-friendly certified compostable sanitary products or reusable menstrual cups where appropriate.",
        "uncertainty_warning": None,
        "is_demo": True
    },
    "carton": {
        "identified_object": "Corrugated Cardboard Box",
        "waste_category": "Dry Waste",
        "confidence": 0.95,
        "explanation": "Multi-layer cellulose corrugated paper packaging material.",
        "disposal_instructions": "Remove plastic packaging tape and staples. Flatten the box completely and place in the dry paper recycling zone.",
        "recycling_possibility": "High (Cellulose Pulp Recycling - Can be reprocessed 5-7 times)",
        "environmental_recommendation": "Reuse boxes for internal storage or shipping before sending to paper recyclers.",
        "uncertainty_warning": None,
        "is_demo": True
    }
}


def get_api_key() -> Optional[str]:
    """Retrieves Gemini API Key from environment or Streamlit secrets."""
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        return key.strip()

    try:
        import streamlit as st
        if "GEMINI_API_KEY" in st.secrets:
            return st.secrets["GEMINI_API_KEY"].strip()
    except Exception:
        pass

    return None


def validate_image_file(uploaded_file, max_size_mb: float = 10.0) -> Tuple[bool, str, Optional[Image.Image]]:
    """
    Validates uploaded image format and size.
    Allowed extensions: jpg, jpeg, png, webp.
    """
    if uploaded_file is None:
        return False, "No file provided.", None

    # Check file size
    if hasattr(uploaded_file, "size") and uploaded_file.size > max_size_mb * 1024 * 1024:
        return False, f"File exceeds maximum allowable size of {max_size_mb} MB.", None

    # Verify image decoding
    try:
        image = Image.open(uploaded_file)
        image_format = image.format.lower() if image.format else ""
        if image_format not in ["jpeg", "jpg", "png", "webp"]:
            return False, f"Unsupported format '{image_format}'. Please upload JPG, PNG, or WEBP.", None
        return True, "Image valid.", image
    except Exception as e:
        return False, f"Unable to decode image: {str(e)}", None


def _apply_rag_references(result: Dict[str, Any]) -> Dict[str, Any]:
    """Retrieve dataset references and attach them to a classification result."""
    query = " ".join([
        str(result.get("identified_object", "")),
        str(result.get("waste_category", "")),
        str(result.get("explanation", "")),
    ])
    result["rag_references"] = retrieve_waste_references(query, top_k=3)
    result["rag_used"] = bool(result["rag_references"])
    return result


def _ground_result_with_rag(result: Dict[str, Any], api_key: str) -> Dict[str, Any]:
    """Use retrieved dataset records to ground a Gemini classification output."""
    result = _apply_rag_references(result)
    references = result["rag_references"]
    if not references:
        return result

    context = format_retrieved_context(references)
    grounding_prompt = f"""
    You are WasteWise AI. Use the retrieved reference records as supporting evidence.
    Correct category, disposal guidance, recycling possibility, and team guidance only
    when the evidence applies. Preserve the existing schema and do not invent facts.

    Existing classification:
    {json.dumps(result, ensure_ascii=False)}

    Retrieved reference records:
    {context}

    Return ONLY a valid JSON object with this exact schema:
    {{
        "identified_object": "Name",
        "waste_category": "Wet Waste" | "Dry Waste" | "Sanitary Waste" | "Special Care Waste",
        "confidence": 0.95,
        "explanation": "Grounded description",
        "disposal_instructions": "Grounded practical and safe directions",
        "recycling_possibility": "Grounded recycling value",
        "environmental_recommendation": "Grounded sustainability advice",
        "uncertainty_warning": null
    }}
    """

    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        response = genai.GenerativeModel("gemini-1.5-flash").generate_content(grounding_prompt)
        if response and response.text:
            grounded = _validate_and_sanitize_response(
                json.loads(_clean_json_response(response.text))
            )
            grounded["is_demo"] = result.get("is_demo", False)
            return _apply_rag_references(grounded)
    except Exception:
        pass

    return result


def classify_waste_image(image: Image.Image, api_key: Optional[str] = None,
                         force_demo: bool = False, demo_key: str = "bottle") -> Dict[str, Any]:
    """
    Classifies a waste item in the provided PIL Image.
    Uses Gemini Vision API when an API key is available and force_demo is False.
    Otherwise gracefully falls back to explicit Demo Mode.
    """
    if force_demo or not (api_key or get_api_key()):
        # Select sample demo based on key or default
        sample = DEMO_CLASSIFICATION_SAMPLES.get(demo_key, DEMO_CLASSIFICATION_SAMPLES["bottle"]).copy()
        sample["is_demo"] = True
        return _apply_rag_references(sample)

    active_key = (api_key or get_api_key()).strip()

    prompt = """
    You are WasteWise AI, an expert autonomous waste segregation and environmental sustainability vision agent.
    Analyze the image carefully and identify the primary waste item.
    Classify it strictly into one of the following 4 categories:
    1. 'Wet Waste' (e.g. food leftovers, vegetable/fruit peels, tea leaves, compostable organic scraps)
    2. 'Dry Waste' (e.g. plastic bottles, paper, cardboard, metal cans, glass bottles, wrappers)
    3. 'Sanitary Waste' (e.g. diapers, sanitary napkins, band-aids, personal hygiene discards)
    4. 'Special Care Waste' (e.g. batteries, e-waste, expired medicines, CFL/tube bulbs, paint/chemical containers)

    CRITICAL SAFETY RULES:
    - If the image is blurry, blank, or completely unclear, specify uncertainty_warning and advise the user to provide a clearer photo.
    - NEVER classify Sanitary Waste as recyclable.
    - Special Care Waste must receive authorized hazardous disposal guidance (never ordinary landfill or manual sorting).
    - Avoid recommending unsafe manual contact with biohazards or broken glass.

    Return ONLY a valid JSON object without surrounding prose or markdown ticks, matching this exact schema:
    {
        "identified_object": "Name of object",
        "waste_category": "Wet Waste" | "Dry Waste" | "Sanitary Waste" | "Special Care Waste",
        "confidence": 0.95,
        "explanation": "Clear 1-2 sentence description of what was identified.",
        "disposal_instructions": "Step-by-step practical and safe disposal directions.",
        "recycling_possibility": "Detailed recycling potential or 'Non-Recyclable'",
        "environmental_recommendation": "Actionable sustainability advice or reduction tip.",
        "uncertainty_warning": null or "Warning message if image is unclear"
    }
    """

    # Attempt 1: Try official google-generativeai SDK
    try:
        import google.generativeai as genai
        genai.configure(api_key=active_key)
        
        # Use available Gemini vision model
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content([prompt, image])
        
        if response and response.text:
            cleaned_text = _clean_json_response(response.text)
            data = json.loads(cleaned_text)
            validated = _validate_and_sanitize_response(data)
            validated["is_demo"] = False
            return _ground_result_with_rag(validated, active_key)
    except Exception as e:
        error_msg = str(e)
        # Attempt fallback to google.genai if installed
        try:
            from google import genai
            from google.genai import types
            client = genai.Client(api_key=active_key)
            
            # Convert PIL to bytes
            buffered = io.BytesIO()
            image.save(buffered, format="JPEG")
            img_bytes = buffered.getvalue()

            res = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[
                    types.Part.from_bytes(data=img_bytes, mime_type="image/jpeg"),
                    prompt
                ]
            )
            if res and res.text:
                cleaned_text = _clean_json_response(res.text)
                data = json.loads(cleaned_text)
                validated = _validate_and_sanitize_response(data)
                validated["is_demo"] = False
                return _ground_result_with_rag(validated, active_key)
        except Exception:
            pass

        # If both fail due to quota, invalid key, or network, return clean error response
        return {
            "identified_object": "Classification Error / Network Issue",
            "waste_category": "Dry Waste",
            "confidence": 0.0,
            "explanation": f"API request failed: {error_msg}. Please check your API key or use Demo Mode.",
            "disposal_instructions": "Ensure you have a valid Gemini API key configured in Settings, or switch to Demo Mode for instant presentation.",
            "recycling_possibility": "Unknown",
            "environmental_recommendation": "Configure Gemini API in the Settings page.",
            "uncertainty_warning": "Could not connect to Gemini Vision service.",
            "is_demo": False,
            "error": True
        }


def _clean_json_response(raw_text: str) -> str:
    """Strips Markdown code block annotations (```json ... ```) from LLM output."""
    text = raw_text.strip()
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()


def _validate_and_sanitize_response(data: Dict[str, Any]) -> Dict[str, Any]:
    """Ensures returned dictionary contains required fields and adheres to domain rules."""
    cat = data.get("waste_category", "Dry Waste")
    if cat not in VALID_CATEGORIES:
        # Match closest category
        cat_lower = str(cat).lower()
        if "wet" in cat_lower or "food" in cat_lower or "organic" in cat_lower:
            cat = "Wet Waste"
        elif "sanitary" in cat_lower or "hygiene" in cat_lower:
            cat = "Sanitary Waste"
        elif "special" in cat_lower or "hazard" in cat_lower or "e-waste" in cat_lower or "battery" in cat_lower:
            cat = "Special Care Waste"
        else:
            cat = "Dry Waste"

    # Enforce Sanitary safety rule: Sanitary is never recyclable
    recycling = data.get("recycling_possibility", "Non-Recyclable")
    if cat == "Sanitary Waste":
        recycling = "Non-Recyclable (Bio-Hazard High Heat Incineration)"

    # Enforce Special Care rule: Special care must have authorized handling
    disposal = data.get("disposal_instructions", "Deliver to designated campus collection point.")
    if cat == "Special Care Waste" and "hazard" not in disposal.lower() and "authoriz" not in disposal.lower():
        disposal = "SPECIAL HANDLING: Store in isolated container and deliver to authorized hazardous waste facility. " + disposal

    return {
        "identified_object": str(data.get("identified_object", "Unspecified Waste Item")),
        "waste_category": cat,
        "confidence": float(data.get("confidence", 0.90)),
        "explanation": str(data.get("explanation", "Identified by WasteWise AI Vision Agent.")),
        "disposal_instructions": disposal,
        "recycling_possibility": recycling,
        "environmental_recommendation": str(data.get("environmental_recommendation", "Practice source segregation.")),
        "uncertainty_warning": data.get("uncertainty_warning", None)
    }
