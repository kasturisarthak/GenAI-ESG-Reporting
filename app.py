# app.py

import streamlit as st
import pandas as pd
import json
import os
from io import StringIO, BytesIO
from datetime import datetime

# --- Helper Module Imports ---
# Ensure these files exist in your project directory
from utils import get_gemini_api_key, load_csv_data, parse_esg_json_report, extract_text_from_screenshot
from ai_logic import extract_and_classify_esg_kpis, detect_greenwashing, benchmark_compliance, generate_esg_summary
from validator import perform_basic_data_checks # Basic validator from validator.py
from visualizer import create_kpi_category_distribution_chart, create_missing_reported_heatmap, create_flagged_sentences_wordcloud
from styling import inject_custom_css # Assuming styling.py contains the inject_custom_css function

# --- App Config ---
st.set_page_config(page_title="GenAI + ESG Data Compliance Checker", page_icon="🌍", layout="wide")

# Initialize session state
if 'analysis_started' not in st.session_state:
    st.session_state['analysis_started'] = False
if 'gemini_api_key_loaded' not in st.session_state:
    st.session_state['gemini_api_key_loaded'] = False

# Apply custom CSS styling
try:
    inject_custom_css()
except:
    # Fallback basic styling if custom CSS fails
    st.markdown("""
    <style>
    .llm-insight-box {
        background-color: #f0f2f6;
        border-left: 4px solid #4CAF50;
        padding: 10px;
        margin: 10px 0;
        border-radius: 5px;
    }
    </style>
    """, unsafe_allow_html=True)

# --- Title ---
st.title("🌍 GenAI + ESG Data Compliance Checker")
st.markdown("Validate sustainability disclosures, detect greenwashing, and benchmark compliance with global standards using AI.")

# --- Sidebar API Config ---
st.sidebar.header("🔐 Gemini API Configuration")

# Check if API key is already set via .env (from utils.py)
try:
    api_key_from_env = get_gemini_api_key()
except:
    api_key_from_env = None

if api_key_from_env:
    st.sidebar.success("API Key loaded from .env")
    st.session_state['gemini_api_key_loaded'] = True
else:
    # If not from .env, prompt user to enter it
    user_api_key_input = st.sidebar.text_input("Enter your Gemini API key", type="password", key="user_api_key_input")
    if user_api_key_input:
        os.environ["GEMINI_API_KEY"] = user_api_key_input
        st.session_state['gemini_api_key_loaded'] = True
        st.sidebar.success("API Key set for this session.")
    else:
        st.sidebar.info("Please provide an API key to enable AI features.")
        st.session_state['gemini_api_key_loaded'] = False

# --- Tabs ---
tab1, tab2, tab3 = st.tabs(["📥 Upload & Configure", "✅ Compliance & Insights", "📤 Export Report"])

# --- Tab 1: Upload ---
with tab1:
    st.header("Step 1: Upload ESG Report & Configure")

    col1, col2 = st.columns(2)

    with col1:
        esg_report_file = st.file_uploader(
            "Upload ESG Report (JSON with KPIs or Screenshot)",
            type=["json", "png", "jpg", "jpeg"],
            key="esg_report_file_uploader"
        )
        if esg_report_file:
            st.session_state["esg_report_uploaded_file"] = esg_report_file
            if esg_report_file.name.endswith(".json"):
                try:
                    esg_data_json = parse_esg_json_report(esg_report_file) # Use parser from utils
                    st.session_state["esg_report_data_json"] = esg_data_json
                    st.success("ESG Report JSON uploaded and parsed.")
                    with st.expander("Preview Parsed JSON"):
                        st.json(esg_data_json)
                    st.session_state.pop("esg_report_image_context", None)
                    st.session_state.pop("esg_report_text_context", None)
                except json.JSONDecodeError:
                    st.error("Invalid JSON file. Please upload a valid JSON.")
                    st.session_state.pop("esg_report_uploaded_file", None)
                    st.session_state.pop("esg_report_data_json", None)
                except Exception as e:
                    st.error(f"Error parsing JSON: {e}")
            else: # It's an image file
                st.session_state["esg_report_image_context"] = esg_report_file
                st.image(esg_report_file, caption="Uploaded ESG Report Screenshot", use_container_width=True)
                with st.spinner("Extracting text from screenshot (OCR placeholder)..."):
                    try:
                        text_context = extract_text_from_screenshot(esg_report_file) # From utils.py
                        st.session_state["esg_report_text_context"] = text_context
                    except Exception as e:
                        st.error(f"Error extracting text from image: {e}")
                        text_context = "Error extracting text from image."
                        st.session_state["esg_report_text_context"] = text_context
                st.info("Text extraction from image is a placeholder. Install `pytesseract` and Tesseract OCR engine for actual text extraction.")
                with st.expander("Preview Extracted Text"):
                    st.text_area("Extracted Text", text_context, height=150)
                st.session_state.pop("esg_report_data_json", None)
        elif "esg_report_uploaded_file" in st.session_state:
            # If uploader is cleared, clear session state
            st.session_state.pop("esg_report_uploaded_file", None)
            st.session_state.pop("esg_report_data_json", None)
            st.session_state.pop("esg_report_image_context", None)
            st.session_state.pop("esg_report_text_context", None)

    with col2:
        esg_raw_data_file = st.file_uploader(
            "Upload Raw ESG Metrics Data (CSV)",
            type="csv",
            key="esg_raw_data_file_uploader"
        )
        if esg_raw_data_file:
            st.session_state["esg_raw_data_uploaded_file"] = esg_raw_data_file
            try:
                df_esg_raw = load_csv_data(esg_raw_data_file)
                st.session_state["df_esg_raw"] = df_esg_raw
                st.success(f"Raw ESG data uploaded. {len(df_esg_raw)} rows detected.")
                with st.expander("Preview Raw ESG Data"):
                    st.dataframe(df_esg_raw.head())
                
                # Perform basic data checks using validator.py
                try:
                    basic_checks = perform_basic_data_checks(df_esg_raw)
                    st.session_state['basic_raw_data_checks'] = basic_checks
                    with st.expander("Basic Raw Data Checks"):
                        st.json(basic_checks)
                except Exception as e:
                    st.error(f"Error performing basic data checks: {e}")
                    st.session_state['basic_raw_data_checks'] = {"error": str(e)}
            except Exception as e:
                st.error(f"Error loading CSV data: {e}")
        elif "esg_raw_data_uploaded_file" in st.session_state:
            st.session_state.pop("esg_raw_data_uploaded_file", None)
            st.session_state.pop("df_esg_raw", None)
            st.session_state.pop("basic_raw_data_checks", None)

    st.markdown("---")
    st.subheader("⚙️ Compliance Standard Selection")
    
    # Placeholder for compliance standards selection
    selected_standards = st.multiselect(
        "Select Compliance Standards for Benchmarking (AI context for now)",
        ["GRI (Global Reporting Initiative)", "SASB (Sustainability Accounting Standards Board)", "CSRD (Corporate Sustainability Reporting Directive)"],
        default=["GRI (Global Reporting Initiative)"]
    )
    st.session_state['selected_esg_standards'] = selected_standards
    
    if st.button("🚀 Start ESG Analysis", key="start_esg_analysis_button"):
        esg_report_present = "esg_report_uploaded_file" in st.session_state and st.session_state["esg_report_uploaded_file"] is not None
        raw_data_present = "df_esg_raw" in st.session_state and st.session_state["df_esg_raw"] is not None

        if not st.session_state.get('gemini_api_key_loaded', False):
            st.error("Please provide your Gemini API key in the sidebar to start the analysis.")
        elif not esg_report_present and not raw_data_present:
            st.warning("Please upload at least an ESG Report (JSON/screenshot) or Raw ESG Data (CSV) to start the analysis.")
        else:
            st.session_state['analysis_started'] = True
            
            # Prepare context for AI
            esg_ai_context = ""
            if "esg_report_data_json" in st.session_state:
                esg_ai_context += "ESG Report (JSON):\n" + json.dumps(st.session_state["esg_report_data_json"], indent=2) + "\n\n"
            if "df_esg_raw" in st.session_state:
                # Provide a sample of raw data for context, not the whole thing for LLM
                esg_ai_context += "Raw ESG Data (CSV preview):\n" + st.session_state["df_esg_raw"].head().to_string() + "\n\n"
            if "esg_report_text_context" in st.session_state and \
               "OCR functionality is a placeholder" not in st.session_state["esg_report_text_context"]:
                esg_ai_context += "Extracted Text from Screenshot:\n" + st.session_state["esg_report_text_context"] + "\n\n"
            
            if not esg_ai_context.strip():
                st.warning("No sufficient ESG report context (JSON, CSV preview, or extracted text) available for AI analysis.")
                st.session_state['analysis_started'] = False
                st.stop() # Stop execution if no context

            with st.spinner("Running AI-powered ESG analysis... This may take a moment."):
                # 1. KPI Extraction & Classification
                try:
                    st.session_state['extracted_esg_kpis'] = extract_and_classify_esg_kpis(esg_ai_context)
                    if st.session_state['extracted_esg_kpis'].get("error"):
                        st.error(f"KPI Extraction Error: {st.session_state['extracted_esg_kpis']['error']}")
                        st.info(f"Details: {st.session_state['extracted_esg_kpis'].get('details', 'No further details.')}")
                except Exception as e:
                    st.error(f"Error during KPI extraction: {e}")
                    st.session_state['extracted_esg_kpis'] = {"error": str(e)}

                # 2. Greenwashing Detection
                text_for_greenwashing = []
                if "esg_report_data_json" in st.session_state:
                    # Look for specific fields in your JSON structure that might contain narrative
                    json_data = st.session_state["esg_report_data_json"]
                    if 'narrative_summary' in json_data:
                        text_for_greenwashing.append(json_data["narrative_summary"])
                    if 'descriptions' in json_data and isinstance(json_data['descriptions'], list):
                        for desc in json_data['descriptions']:
                            text_for_greenwashing.append(desc)
                    if 'kpis' in json_data and isinstance(json_data['kpis'], list):
                        for kpi in json_data['kpis']:
                            if 'description' in kpi: # If individual KPIs have descriptions
                                text_for_greenwashing.append(kpi['description'])

                if st.session_state.get("esg_report_text_context") and \
                   "OCR functionality is a placeholder" not in st.session_state["esg_report_text_context"]:
                    text_for_greenwashing.append(st.session_state["esg_report_text_context"])
                
                # Fallback: if no specific narrative sections found, use the general AI context
                if not text_for_greenwashing:
                    text_for_greenwashing.append(esg_ai_context) # Might be too broad, but ensures AI gets some input
                    st.info("No specific narrative sections for greenwashing detection. Using general report context.")

                try:
                    st.session_state['greenwashing_flags'] = detect_greenwashing(text_for_greenwashing)
                    if st.session_state['greenwashing_flags'] and st.session_state['greenwashing_flags'][0].get("error"):
                        st.error(f"Greenwashing Detection Error: {st.session_state['greenwashing_flags'][0].get('error', 'Unknown error')}")
                        st.info(f"Details: {st.session_state['greenwashing_flags'][0].get('details', 'No further details.')}")
                except Exception as e:
                    st.error(f"Error during greenwashing detection: {e}")
                    st.session_state['greenwashing_flags'] = [{"error": str(e)}]

                # 3. Compliance Benchmarking
                compliance_standard_text_map = {
                    "GRI (Global Reporting Initiative)": "GRI Core Standards focus on impacts of the organization on economy, environment, and people. Key disclosures include: GHG Emissions (Scope 1, 2, 3), Energy Consumption, Water Withdrawal, Waste, Employee Diversity, Board Diversity, Anti-corruption.",
                    "SASB (Sustainability Accounting Standards Board)": "SASB standards are industry-specific and financially material. Example metrics for a tech company: Energy Management (GHG emissions, energy consumption), Water Management, Data Security, Employee Diversity & Inclusion.",
                    "CSRD (Corporate Sustainability Reporting Directive)": "CSRD requires reporting on environmental (climate change, pollution, water, biodiversity), social (workforce, communities, consumers), and governance (business conduct, management systems) issues, often more granular than GRI/SASB."
                }
                
                selected_standards_context = "\n".join([
                    compliance_standard_text_map[s] for s in st.session_state['selected_esg_standards'] if s in compliance_standard_text_map
                ])
                if not selected_standards_context:
                    selected_standards_context = "No specific compliance standards selected or their definitions are missing. Please select standards."

                try:
                    st.session_state['compliance_report'] = benchmark_compliance(
                        st.session_state['extracted_esg_kpis'], # Pass the dict containing "extracted_kpis"
                        selected_standards_context
                    )
                    if st.session_state['compliance_report'].get("error"):
                        st.error(f"Compliance Benchmarking Error: {st.session_state['compliance_report'].get('error', 'Unknown error')}")
                        st.info(f"Details: {st.session_state['compliance_report'].get('details', 'No further details.')}")
                except Exception as e:
                    st.error(f"Error during compliance benchmarking: {e}")
                    st.session_state['compliance_report'] = {"error": str(e)}

                # 4. Generate AI Summary
                try:
                    st.session_state['ai_summary_esg'] = generate_esg_summary(
                        validation_results=st.session_state.get('basic_raw_data_checks', {}),
                        greenwashing_flags=st.session_state['greenwashing_flags'],
                        compliance_report=st.session_state['compliance_report']
                    )
                except Exception as e:
                    st.error(f"Error generating AI summary: {e}")
                    st.session_state['ai_summary_esg'] = f"Error generating summary: {e}"

            st.success("ESG analysis complete! Switch to 'Compliance & Insights' tab.")
            st.rerun() # Rerun to update the display in Tab 2

# --- Tab 2: Compliance & Insights ---
with tab2:
    st.header("Step 2: Compliance & Insights")

    if st.session_state.get('analysis_started', False):
        st.subheader("📊 Extracted ESG KPIs")
        extracted_kpis_data = st.session_state.get('extracted_esg_kpis', {})
        
        # Check for error first
        if extracted_kpis_data.get("error"):
            st.error(f"Error extracting KPIs: {extracted_kpis_data['error']}. See 'Upload & Configure' tab for details.")
        elif extracted_kpis_data and "extracted_kpis" in extracted_kpis_data and extracted_kpis_data["extracted_kpis"]:
            df_kpis = pd.DataFrame(extracted_kpis_data["extracted_kpis"])
            st.dataframe(df_kpis, use_container_width=True)

            # --- Visual Insights ---
            st.markdown("#### Visual Insights")
            
            # 1. KPI Category Distribution Chart
            st.write("##### KPI Category Distribution (E/S/G)")
            try:
                chart_kpi_dist = create_kpi_category_distribution_chart(df_kpis)
                st.altair_chart(chart_kpi_dist, use_container_width=True)
            except Exception as e:
                st.error(f"Error generating KPI Category Distribution Chart: {e}")
                st.info("Ensure the `visualizer.py` functions are correctly implemented and data is suitable.")

            # 2. Missing vs Reported Metrics Heatmap
            st.write("##### Missing vs. Reported Metrics Heatmap")
            try:
                heatmap = create_missing_reported_heatmap(df_kpis)
                st.altair_chart(heatmap, use_container_width=True)
            except Exception as e:
                st.error(f"Error generating Missing vs. Reported Metrics Heatmap: {e}")
                st.info("Ensure the `visualizer.py` functions are correctly implemented and data is suitable.")

            # 3. Flagged Sentences Word Cloud
            st.write("##### Keywords from Greenwashing Flag Reasons")
            try:
                wordcloud_fig = create_flagged_sentences_wordcloud(st.session_state.get('greenwashing_flags', []))
                st.pyplot(wordcloud_fig) # For matplotlib/pyplot
            except Exception as e:
                st.error(f"Error generating Word Cloud: {e}")
                st.info("Ensure the `wordcloud` library is installed and `visualizer.py` function is correct.")
                st.warning("If the word cloud does not appear, ensure there are greenwashing flags with 'reason' text.")

        else:
            st.info("No ESG KPIs extracted or analysis not run, or an error occurred during extraction.")

        st.subheader("🌱 Greenwashing Detection")
        greenwashing_flags = st.session_state.get('greenwashing_flags', [])
        
        # Check for error first (from ai_logic's return)
        if greenwashing_flags and greenwashing_flags[0].get("error"):
            st.error(f"Error detecting greenwashing: {greenwashing_flags[0].get('error', 'Unknown error')}. See 'Upload & Configure' tab for details.")
        elif greenwashing_flags: # If not empty list or error
            for idx, flag in enumerate(greenwashing_flags):
                st.error(f"⚠️ Flag {idx + 1}: {flag.get('flagged_text', 'N/A')}")
                st.write(f"**Reason**: {flag.get('reason', 'N/A')}")
                st.markdown("---")
        else:
            st.success("✅ No significant greenwashing phrases detected by AI.")

        st.subheader("📊 Compliance Benchmarking")
        compliance_report = st.session_state.get('compliance_report', {})
        
        # Check for error first (from ai_logic's return)
        if compliance_report.get("error"):
            st.error(f"Error benchmarking compliance: {compliance_report.get('error', 'Unknown error')}. See 'Upload & Configure' tab for details.")
        elif compliance_report:
            st.write(f"**Overall Alignment Percentage**: {compliance_report.get('overall_alignment_percentage', 'N/A')}%")
            st.write(f"**Alignment Notes**: {compliance_report.get('alignment_notes', 'N/A')}")

            if compliance_report.get('missing_kpis'):
                st.warning("Missing Core KPIs:")
                for kpi in compliance_report['missing_kpis']:
                    st.markdown(f"- {kpi}")
            if compliance_report.get('non_aligned_formats'):
                st.warning("Non-Aligned Formats:")
                for item in compliance_report['non_aligned_formats']:
                    st.markdown(f"- **Metric**: {item.get('metric', 'N/A')} - **Issue**: {item.get('issue', 'N/A')}")
            if compliance_report.get('suggestions'):
                st.info("Suggested Improvements:")
                for suggestion in compliance_report['suggestions']:
                    st.markdown(f"- {suggestion}")
        else:
            st.info("Compliance benchmarking results not available or an error occurred during benchmarking.")

        st.subheader("🧠 AI Summary & Recommendations")
        ai_summary_text = st.session_state.get('ai_summary_esg', "AI summary will appear here after analysis.")
        st.markdown(f"<div class='llm-insight-box'>{ai_summary_text}</div>", unsafe_allow_html=True)
    else:
        st.info("Please go to the 'Upload & Configure' tab and click '🚀 Start ESG Analysis' first to see results.")

# --- Tab 3: Export Report ---
with tab3:
    st.header("Step 3: Export Your Report")

    # Only enable download buttons if analysis has been run
    if st.session_state.get('analysis_started', False):
        report_content = {
            "timestamp": datetime.now().isoformat(),
            "extracted_esg_kpis": st.session_state.get("extracted_esg_kpis", {"status": "Not Run"}),
            "greenwashing_flags": st.session_state.get("greenwashing_flags", {"status": "Not Run"}),
            "compliance_report": st.session_state.get("compliance_report", {"status": "Not Run"}),
            "ai_summary": st.session_state.get("ai_summary_esg", "Not generated yet."),
            "basic_raw_data_checks": st.session_state.get("basic_raw_data_checks", {"status": "Not Run"})
        }

        # JSON Report Download
        report_json = json.dumps(report_content, indent=2)
        st.download_button(
            "📥 Download JSON Report",
            report_json,
            file_name="esg_compliance_report.json",
            mime="application/json",
            key="download_json_report_btn"
        )

        # Generate annotated CSV for KPIs
        annotated_kpi_csv = ""
        extracted_kpis_for_csv = report_content['extracted_esg_kpis'].get('extracted_kpis', [])
        if extracted_kpis_for_csv:
            try:
                df_annotated_kpis = pd.DataFrame(extracted_kpis_for_csv)
                # Add a simplified alignment status to CSV if possible
                compliance_summary = report_content['compliance_report'].get('alignment_notes', 'N/A')
                df_annotated_kpis['overall_compliance_note'] = compliance_summary
                
                annotated_kpi_csv = df_annotated_kpis.to_csv(index=False).encode('utf-8')
            except Exception as e:
                st.error(f"Could not generate annotated KPI CSV due to an error: {e}")

        if annotated_kpi_csv:
            st.download_button(
                "📈 Download Annotated KPIs (CSV)",
                annotated_kpi_csv,
                file_name="esg_kpis_annotated.csv",
                mime="text/csv",
                key="download_csv_report_btn"
            )

        # Markdown Report
        report_md = f"""# ESG Compliance Analysis Summary - {report_content['timestamp']}

## Overall AI Summary & Recommendations
{report_content['ai_summary']}

## Extracted ESG KPIs
```json
{json.dumps(report_content['extracted_esg_kpis'].get('extracted_kpis', []), indent=2)}
```

## Greenwashing Detection
{json.dumps(report_content["greenwashing_flags"], indent=2)}

## Compliance Benchmarking
**Overall Alignment:** {report_content["compliance_report"].get("overall_alignment_percentage", "N/A")}%
**Notes:** {report_content["compliance_report"].get("alignment_notes", "N/A")}

**Missing KPIs:**
```json
{json.dumps(report_content["compliance_report"].get("missing_kpis", []), indent=2)}
```

**Non-Aligned Formats:**
```json
{json.dumps(report_content["compliance_report"].get("non_aligned_formats", []), indent=2)}
```

**Suggestions:**
```json
{json.dumps(report_content["compliance_report"].get("suggestions", []), indent=2)}
```

## Basic Raw Data Checks
```json
{json.dumps(report_content["basic_raw_data_checks"], indent=2)}
```

---
*Generated by GenAI + ESG Data Compliance Checker*
"""
        
        st.download_button(
            "📝 Download Markdown Report",
            report_md,
            file_name="esg_compliance_report.md",
            mime="text/markdown"
        )
    else:
        st.info("Run the ESG analysis process in the 'Upload & Configure' tab to generate a report.")

# --- Reset Button ---
st.sidebar.markdown("---")
if st.sidebar.button("🔄 Reset App", key="reset_app_button"):
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()

# --- Footer ---
st.markdown("---")
st.markdown(
    "💡 **Note**: This is a demonstration app. Ensure you have proper API keys and required dependencies installed."
)