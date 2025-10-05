# styling.py
import streamlit as st

def inject_custom_css():
    st.markdown("""
    <style>
        /* Main container styling */
        .stApp {
            background-color: #0e1117; /* Dark background */
            color: #ffffff; /* White text */
        }

        /* Header styling */
        h1, h2, h3, h4, h5, h6 {
            color: #ffffff;
        }

        /* Sidebar styling */
        .stSidebar {
            background-color: #1a1e24; /* Slightly lighter dark for sidebar */
            color: #ffffff;
        }
        .stSidebar .stButton>button {
            color: #ffffff;
            border-color: #2563eb;
        }

        /* Button styling */
        .stButton>button {
            background-color: #2563eb; /* Primary blue */
            color: white;
            border-radius: 0.5rem;
            padding: 0.75rem 1.25rem;
            border: none;
            transition: background-color 0.2s;
        }
        .stButton>button:hover {
            background-color: #1a56cc;
        }

        /* Expander styling */
        .streamlit-expanderHeader {
            background-color: #1c1f26; /* Darker grey for expanders */
            color: #ffffff;
            border-radius: 0.5rem;
            border: 1px solid #33363e;
        }
        .streamlit-expanderContent {
            background-color: #1c1f26;
            border-radius: 0.5rem;
            border: 1px solid #33363e;
            border-top: none;
            padding: 1rem;
        }

        /* Input widgets (text input, file uploader) */
        .stTextInput>div>div>input, .stFileUploader>div>button {
            background-color: #1c1f26;
            color: #ffffff;
            border: 1px solid #33363e;
        }
        .stTextInput>div>div>input:focus, .stFileUploader>div>button:focus {
            border-color: #2563eb;
            box-shadow: 0 0 0 0.1rem #2563eb;
        }

        /* Info, Warning, Error boxes */
        .stAlert {
            border-radius: 0.5rem;
        }

        /* Custom LLM Insight Box */
        .llm-insight-box {
            background-color: #1c1f26;
            border-left: 5px solid #9333ea; /* Purple border */
            padding: 1rem 1.5rem;
            margin-top: 1.5rem;
            border-radius: 0.5rem;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
            color: #ffffff;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
        }
        .llm-insight-box p {
            margin-bottom: 0.5rem;
        }
        .llm-insight-box h4 {
            color: #9333ea;
            margin-top: 0;
        }

        /* Dataframe styling (default Streamlit dataframe is quite good in dark mode) */
        .stDataFrame {
            color: #ffffff;
        }

        /* Tabs styling */
        .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
            font-size: 1rem;
            font-weight: bold;
            color: #ffffff; /* Make tab text white */
        }
        .stTabs [data-baseweb="tab-list"] button {
            background-color: #1c1f26; /* Tab background */
            border-bottom: 2px solid transparent; /* default border */
        }
        .stTabs [data-baseweb="tab-list"] button[aria-selected="true"] {
            border-bottom: 2px solid #2563eb; /* Active tab border */
            color: #2563eb;
        }
        .stTabs [data-baseweb="tab-list"] button:hover {
            background-color: #2a2e35; /* Hover effect */
        }


    </style>
    """, unsafe_allow_html=True)