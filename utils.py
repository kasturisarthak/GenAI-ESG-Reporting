# utils.py

import os
import pandas as pd
import json
from io import StringIO, BytesIO
from dotenv import load_dotenv
from PIL import Image # Used for image processing, even for placeholder OCR
# import pytesseract # Uncomment and install pytesseract if you set up actual OCR


def get_gemini_api_key():
    """
    Loads the Gemini API key from environment variables (first .env, then system).
    """
    load_dotenv() # Load environment variables from .env file
    return os.getenv("GEMINI_API_KEY")

def load_csv_data(uploaded_file) -> pd.DataFrame:
    """
    Loads CSV data from an uploaded Streamlit file.

    Args:
        uploaded_file: A file object from st.file_uploader.

    Returns:
        pd.DataFrame: The loaded DataFrame.
    """
    if uploaded_file is not None:
        # To read file as string
        stringio = StringIO(uploaded_file.getvalue().decode("utf-8"))
        df = pd.read_csv(stringio)
        return df
    return pd.DataFrame() # Return empty DataFrame if no file

def parse_esg_json_report(uploaded_file) -> dict:
    """
    Parses a JSON file expected to contain ESG report data.
    This function can be enhanced to validate specific ESG schemas.

    Args:
        uploaded_file: A file object from st.file_uploader.

    Returns:
        dict: The parsed JSON data.
    """
    if uploaded_file is not None:
        # Directly load the JSON content
        json_data = json.load(uploaded_file)
        return json_data
    return {} # Return empty dict if no file

def extract_text_from_screenshot(image_file) -> str:
    """
    Placeholder for OCR (Optical Character Recognition) to extract text from an image.
    
    To implement actual OCR:
    1. Uncomment `import pytesseract`
    2. Install `pytesseract` (pip install pytesseract)
    3. Install the Tesseract OCR engine on your system (e.g., via apt-get, brew, or exe installer).
       - Windows: Download from https://tesseract-ocr.github.io/tessdoc/Downloads.html
       - macOS: `brew install tesseract`
       - Linux: `sudo apt-get install tesseract-ocr`
    4. You might need to set `pytesseract.pytesseract.tesseract_cmd = r'<path_to_your_tesseract_executable>'`

    Args:
        image_file: A file object from st.file_uploader.

    Returns:
        str: Extracted text or a placeholder message.
    """
    if image_file is not None:
        # Example using PIL (Pillow) to open image
        image = Image.open(image_file)
        
        # Placeholder for actual OCR:
        # try:
        #     text = pytesseract.image_to_string(image)
        #     return text
        # except Exception as e:
        #     return f"OCR failed: {e}. Ensure Tesseract is installed and path is set."
        
        return "OCR functionality is a placeholder. For real OCR, install `pytesseract` and Tesseract engine."
    return "No image provided for text extraction."