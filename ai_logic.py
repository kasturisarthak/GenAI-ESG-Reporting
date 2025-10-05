# ai_logic.py

import google.generativeai as genai
import os
import json
import logging
import time # For time.sleep
import random # For random jitter
from typing import Union
from google.api_core.exceptions import ResourceExhausted, InternalServerError # For API errors like 429

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- Retry Configuration ---
MAX_RETRIES = 5             # Maximum number of times to retry an API call
INITIAL_RETRY_DELAY = 5     # INCREASED: Initial delay in seconds before first retry
RETRY_JITTER_MAX = 1.0      # Increased max random additional delay

# --- Gemini Model Configuration ---
def _get_gemini_model():
    """Configures and returns the Gemini model."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        logging.error("GEMINI_API_KEY not found in environment variables. Please set it in your .env file or Streamlit sidebar.")
        raise ValueError("GEMINI_API_KEY is not set. Please provide it to enable AI features.")
    
    genai.configure(api_key=api_key)
    # CHANGED MODEL: Switching to gemini-1.5-flash-latest for better free-tier performance
    logging.info("Attempting to initialize Gemini 1.5 Flash Latest model (more free-tier friendly).")
    return genai.GenerativeModel('models/gemini-2.5-flash') # <<< CHANGED MODEL NAME HERE

# Initialize model globally once. If it fails, subsequent calls will handle 'None'.
gemini_model = None
try:
    gemini_model = _get_gemini_model()
    logging.info("Gemini model initialized successfully.")
except ValueError as e:
    logging.error(f"Error during initial Gemini model setup: {e}")
except Exception as e:
    logging.error(f"An unexpected error occurred during Gemini model initialization: {e}", exc_info=True)


# --- Helper for parsing JSON from Gemini responses ---
def _parse_gemini_json_response(response_text: str) -> Union[dict, list]:
    """
    Attempts to parse JSON from Gemini's text response, handling common markdown formatting.
    Returns the parsed JSON object (dict or list). Raises ValueError on parsing failure.
    """
    cleaned_text = response_text.strip()
    
    # Common issue: Gemini might wrap JSON in markdown code blocks (e.g., ```json...```)
    if cleaned_text.startswith("```json") and cleaned_text.endswith("```"):
        cleaned_text = cleaned_text[7:-3].strip() # Remove '```json' and '```'
    elif cleaned_text.startswith("```") and cleaned_text.endswith("```"):
        cleaned_text = cleaned_text[3:-3].strip() # Remove generic '```'

    try:
        parsed_data = json.loads(cleaned_text)
        return parsed_data
    except json.JSONDecodeError as e:
        logging.error(f"Failed to decode JSON from AI response: {e}")
        logging.debug(f"Malformed JSON response text (first 500 chars): {cleaned_text[:500]}...")
        raise ValueError(f"AI returned invalid JSON: {e}")
    except Exception as e:
        logging.error(f"An unexpected error occurred during JSON parsing: {e}", exc_info=True)
        raise ValueError(f"Unexpected error parsing AI response: {e}")


# --- ESG AI Functions ---

def _call_gemini_with_retry(prompt: str) -> str:
    """
    Internal helper to call Gemini's generate_content with retry logic.
    Raises an exception if all retries fail.
    """
    if not gemini_model:
        raise ValueError("AI model not initialized. Check API key in sidebar.")

    response = None
    retry_count = 0
    while retry_count < MAX_RETRIES:
        try:
            logging.info(f"API Call Attempt {retry_count + 1}/{MAX_RETRIES}")
            response = gemini_model.generate_content(prompt)
            return response.text # Return text directly on success
        except ResourceExhausted as e: # This is the 429 quota error
            retry_count += 1
            if retry_count == MAX_RETRIES:
                logging.error(f"Max retries reached for ResourceExhausted. Last error: {e}")
                raise e # Re-raise the quota error if max retries reached

            # Exponential backoff with jitter
            # Increased initial delay and jitter
            wait_time = INITIAL_RETRY_DELAY * (2 ** (retry_count - 1)) + random.uniform(0, RETRY_JITTER_MAX)
            
            logging.warning(f"Quota exceeded (429) on attempt {retry_count}. Retrying in {wait_time:.2f} seconds...")
            time.sleep(wait_time)
        except Exception as e: # Catch any other general exceptions
            logging.error(f"An unexpected error occurred during Gemini API call on attempt {retry_count + 1}: {e}", exc_info=True)
            raise e # Re-raise immediately for other error types
    
    # Should not be reached if exceptions are always raised, but as a safeguard
    raise Exception("API call failed after multiple retries for an unknown reason.")


def extract_and_classify_esg_kpis(esg_data_context: str) -> dict:
    """
    Extracts and classifies ESG KPIs from provided text context using Gemini.
    """
    if not esg_data_context or not esg_data_context.strip():
        logging.warning("No ESG data context provided for KPI extraction. Returning empty result.")
        return {"extracted_kpis": [], "error": "No ESG data context provided."}

    prompt = f"""
    Review the following ESG report data. Identify key quantitative and qualitative ESG metrics.
    For each metric, classify it into Environmental (E), Social (S), or Governance (G).
    Flag if any core metrics appear missing, vague, or ambiguously defined (use "Missing", "Vague", "Poorly Defined", or "None").
    Provide a confidence score (1-5, where 5 is highly confident) for the classification and flagging.

    Return the output as a JSON array of objects, where each object has the following keys:
    "metric": (string, the name of the ESG metric)
    "value": (string, the reported value or status, e.g., "N/A", "In planning", "200,000 kWh", "Yes/No", "Description of initiative")
    "category": (string, "Environmental", "Social", "Governance", or "Unclassified")
    "flag": (string, e.g., "Missing", "Vague", "Poorly Defined", "None", "Incomplete data")
    "confidence": (integer, 1-5, representing AI's confidence in its classification and flag)

    ESG Report Data:
    ```
    {esg_data_context}
    ```
    """
    
    try:
        response_text = _call_gemini_with_retry(prompt) # Use the retry helper
        logging.info(f"Received response for KPI extraction. Length: {len(response_text)}")
        
        kpis_data = _parse_gemini_json_response(response_text)
        
        if not isinstance(kpis_data, list):
            logging.warning("AI did not return a JSON array for KPI extraction. Expected a list of KPIs.")
            return {"extracted_kpis": [], "error": "AI returned data in an unexpected format (not a list).", "details": response_text}
        
        return {"extracted_kpis": kpis_data, "error": None}
    except Exception as e:
        return {"extracted_kpis": [], "error": f"AI processing failed for KPI extraction: {e}", "details": str(e)}


def detect_greenwashing(text_sections: list[str]) -> list[dict]:
    """
    Scans text sections for potential greenwashing phrases.
    """
    combined_text = "\n---\n".join(section.strip() for section in text_sections if section and section.strip())
    
    if not combined_text:
        logging.info("No text content provided for greenwashing detection. Returning empty result.")
        return []

    prompt = f"""
    Analyze the following text sections from an ESG report for potential greenwashing.
    Identify any vague promises, exaggerations, or claims lacking measurable data, specific scope definitions, or clear timelines.
    For each identified instance, explain concisely why it might raise a red flag. Focus on lack of specificity, measurability, or verifiability.

    Return the output as a JSON array of objects, where each object has the following keys:
    "flagged_text": (string, the exact phrase or sentence identified)
    "reason": (string, a concise explanation of why it's a red flag, e.g., "Too broad, lacks specific targets", "No quantifiable data provided", "Timeline is undefined")

    If no greenwashing is detected, return an empty JSON array `[]`.

    Text sections:
    ```
    {combined_text}
    ```
    """

    try:
        response_text = _call_gemini_with_retry(prompt) # Use the retry helper
        logging.info(f"Received response for greenwashing detection. Length: {len(response_text)}")

        flags = _parse_gemini_json_response(response_text)
        
        if not isinstance(flags, list):
            logging.warning("AI did not return a JSON array for greenwashing flags. Expected a list.")
            return [{"flagged_text": "", "reason": "AI returned greenwashing data in an unexpected format (not a list).", "error": True, "details": response_text}]
        
        return flags 

    except Exception as e:
        return [{"flagged_text": "", "reason": f"AI processing failed for greenwashing detection: {e}", "error": True, "details": str(e)}]


def benchmark_compliance(esg_kpis: dict, compliance_standards: str) -> dict:
    """
    Benchmarks extracted ESG KPIs against provided compliance standards (GRI, SASB, CSRD).
    """
    extracted_kpis_list = esg_kpis.get("extracted_kpis", [])
    if not extracted_kpis_list:
        logging.warning("No KPIs provided for compliance benchmarking. Returning default report.")
        return {"overall_alignment_percentage": 0, "missing_kpis": [], "non_aligned_formats": [], "suggestions": [], "alignment_notes": "No KPIs found for benchmarking.", "error": None}

    if not compliance_standards or not compliance_standards.strip():
        logging.warning("No compliance standards context provided for benchmarking.")
        return {"overall_alignment_percentage": 0, "missing_kpis": [], "non_aligned_formats": [], "suggestions": [], "alignment_notes": "No compliance standards context provided.", "error": None}


    kpis_str = json.dumps(extracted_kpis_list, indent=2)

    prompt = f"""
    Given the following extracted ESG metrics and key aspects of compliance standards (GRI, SASB, CSRD):

    Extracted ESG Metrics:
    ```json
    {kpis_str}
    ```

    Compliance Standards Context:
    ```
    {compliance_standards}
    ```

    Assess the alignment of the extracted metrics with the provided standards.
    Identify:
    - "missing_kpis": (array of strings) Which core KPIs appear to be entirely missing based on the standards.
    - "non_aligned_formats": (array of objects) Which reported metrics are non-aligned in format (e.g., qualitative when quantitative is expected, unclear units), providing "metric" and "issue".
    - "suggestions": (array of strings) Provide concrete suggestions on how to improve alignment for each identified gap or non-alignment, focusing on actionable steps.
    - "overall_alignment_percentage": (integer, 0-100) an overall alignment percentage based on the provided context, considering completeness and quality of reported metrics against the standards.
    - "alignment_notes": (string) A brief summary of the alignment findings.

    Return the output as a JSON object with the specified keys.
    """

    try:
        response_text = _call_gemini_with_retry(prompt) # Use the retry helper
        logging.info(f"Received response for compliance benchmarking. Length: {len(response_text)}")

        compliance_data = _parse_gemini_json_response(response_text)
        
        return {
            "overall_alignment_percentage": compliance_data.get("overall_alignment_percentage", 0),
            "missing_kpis": compliance_data.get("missing_kpis", []),
            "non_aligned_formats": compliance_data.get("non_aligned_formats", []),
            "suggestions": compliance_data.get("suggestions", []),
            "alignment_notes": compliance_data.get("alignment_notes", "No specific alignment notes from AI."),
            "error": None
        }
    except Exception as e:
        return {"overall_alignment_percentage": 0, "missing_kpis": [], "non_aligned_formats": [], "suggestions": [], "alignment_notes": f"AI processing failed for benchmarking: {e}", "error": True, "details": str(e)}


def generate_esg_summary(validation_results: dict, greenwashing_flags: list, compliance_report: dict) -> str:
    """
    Generates a comprehensive AI summary of ESG validation findings.
    """
    if not gemini_model:
        return "AI insights not available. Gemini model not initialized. Check API key."

    prompt = f"""
    Based on the following ESG data validation, greenwashing detection, and compliance benchmarking results,
    generate a concise, actionable summary for an ESG team or auditor.
    Highlight key findings, critical issues, and prioritize improvement suggestions.

    Basic Raw Data Checks:
    {json.dumps(validation_results, indent=2)}

    Greenwashing Flags:
    {json.dumps(greenwashing_flags, indent=2)}

    Compliance Report:
    {json.dumps(compliance_report, indent=2)}

    Please structure your summary with sections like:
    1. Overall Assessment (e.g., "Initial review indicates...", "Strong performance in X, but Y needs attention.")
    2. Data Completeness & Quality (Referencing 'Basic Raw Data Checks' and KPI extraction results)
    3. Greenwashing Observations (Highlighting common issues or significant flags)
    4. Compliance Gaps & Recommendations (Summarizing missing KPIs, non-aligned formats, and key suggestions)
    5. Prioritized Next Steps (Clear, actionable recommendations)

    Be professional, direct, and concise. Avoid jargon where simpler language suffices.
    """

    try:
        response_text = _call_gemini_with_retry(prompt) # Use the retry helper
        logging.info(f"Received response for ESG summary. Length: {len(response_text)}")
        return response_text
    except Exception as e:
        return f"Failed to generate AI summary: {e}. Please check your API key, input data, or try again."