import requests
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import pandas as pd

import requests
import json
import logging
from typing import Dict, Optional

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def get_company_info(company_number: str, api_key: str) -> Optional[Dict]:
    """
    Fetch basic company information from UK Companies House API.
    
    Args:
        company_number (str): UK company registration number
        api_key (str): Companies House API key
        
    Returns:
        Dict containing company information or None if error
    """
    try:
        url = f"https://api.company-information.service.gov.uk/company/{company_number}"
        
        # Companies House uses HTTP basic auth with API key as username
        response = requests.get(url, auth=(api_key, ''))
        response.raise_for_status()
        
        company_data = response.json()
        logging.info(f"Successfully fetched company info for {company_number}")
        
        # Extract key information
        return {
            "company_number": company_data.get("company_number"),
            "company_name": company_data.get("company_name"),
            "company_status": company_data.get("company_status"),
            "company_type": company_data.get("type"),
            "incorporation_date": company_data.get("date_of_creation"),
            "registered_office_address": company_data.get("registered_office_address"),
            "sic_codes": company_data.get("sic_codes", []),
            "last_accounts": company_data.get("accounts", {}).get("last_accounts", {}),
            "confirmation_statement": company_data.get("confirmation_statement", {})
        }
        
    except requests.exceptions.RequestException as e:
        logging.error(f"Error fetching company info for {company_number}: {e}")
        return None

# Example usage
if __name__ == "__main__":
    # Replace with your Companies House API key
    API_KEY = "682a9796-9b96-4dd4-91a4-996aedbb8062"
    COMPANY_NUMBER = "00000006"  # Example company number
    
    if API_KEY == "682a9796-9b96-4dd4-91a4-996aedbb8062":
        company_info = get_company_info(COMPANY_NUMBER, API_KEY)
        
        if company_info:
            print(json.dumps(company_info, indent=2))
        else:
            print("Failed to fetch company information")
    else:
        print("Please set your Companies House API key")