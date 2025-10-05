# 🌍 GenAI + ESG Data Compliance Checker

## 📚 Table of Contents

* [Project Overview](#project-overview)
* [Features](#features)
* [How It Works](#how-it-works)
* [Visual Insights](#visual-insights)
* [Tech Stack](#tech-stack)
* [Getting Started](#getting-started)

  * [Prerequisites](#prerequisites)
  * [Installation](#installation)
  * [Google Gemini API Key Setup](#google-gemini-api-key-setup)
  * [Running the Application](#running-the-application)
* [Usage Guide](#usage-guide)
* [Sample Files (for Testing)](#sample-files-for-testing)
* [Project Structure](#project-structure)
* [Future Enhancements](#future-enhancements)
* [License](#license)
* [Contributing](#contributing)

---

## 🧭 Project Overview

The **GenAI + ESG Data Compliance Checker** is a powerful yet lightweight Streamlit application built for ESG professionals, analysts, and reporting teams. It helps validate ESG and sustainability disclosures using the **free-tier Google Gemini API** to:

* Extract KPIs
* Detect greenwashing indicators
* Benchmark compliance with global ESG standards
* Deliver AI-powered, actionable summaries

All of this is designed for full development and deployment **inside VS Code** using Python.

---

## 🚀 Features

### ✅ Flexible ESG Report Upload

* Accepts structured ESG metrics in **CSV** format
* Parses ESG KPIs & descriptions from **JSON** files
* Allows **image uploads** (screenshot reports) for future OCR integration (placeholder for now)

### 🧠 AI-Powered KPI Extraction & Classification

* Extracts ESG metrics like GHG emissions, diversity %, energy usage
* Classifies into **Environmental**, **Social**, or **Governance**
* Flags missing or vague KPIs for review

### 🌱 Greenwashing Detection

* Analyzes narratives for **vague, exaggerated, or unverifiable claims**
* AI explains why certain phrases may be misleading or non-compliant

### 📊 Compliance Benchmarking

* Benchmarks disclosures against:

  * GRI (Global Reporting Initiative)
  * SASB (Sustainability Accounting Standards Board)
  * CSRD (Corporate Sustainability Reporting Directive)
* Flags missing KPIs, wrong formats, and suggests improvements

### 🧠 AI-Generated ESG Summary

* One-click summary of the **entire analysis**
* Prioritized recommendations from KPI analysis, compliance, and greenwashing detection

### 📤 One-Click Reporting

* Export:

  * 📄 JSON report
  * 📝 Markdown summary
  * 📈 Annotated KPI CSV

---

## ⚙️ How It Works

1. **Upload Inputs**: JSON or CSV (and optionally screenshot)
2. **Context Engine**: Converts uploaded files into AI-readable prompts
3. **AI Orchestration** (via Gemini):

   * Extract KPIs
   * Detect greenwashing
   * Benchmark standards
   * Summarize findings
4. **Streamlit UI** displays results, charts, explanations
5. **Export Section** allows downloading full reports

---

## 📊 Visual Insights

* **KPI Category Distribution Chart** – ESG class breakdown
* **Missing vs. Reported Heatmap** – Gaps in disclosures
* **Greenwashing Word Cloud** – Red flag language by frequency

---

## 🧰 Tech Stack

| Component      | Tool / Library                                |
| -------------- | --------------------------------------------- |
| IDE            | VS Code                                       |
| UI Framework   | Streamlit                                     |
| AI Engine      | Google Gemini API (`gemini-1.5-flash-latest`) |
| Data Handling  | Pandas, JSON                                  |
| Charts         | Altair, Matplotlib, WordCloud                 |
| API Auth       | `python-dotenv`                               |
| Env Management | `venv`                                        |

---

## 🛠 Getting Started

### Prerequisites

* Python 3.9+
* pip
* Git (optional)

### Installation

```bash
git clone https://github.com/your-username/esg-ai-checker.git
cd esg-ai-checker
python -m venv venv
# Windows:
.\venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### Requirements

**`requirements.txt`:**

```txt
streamlit==1.36.0
pandas==2.2.2
google-generativeai==0.6.0
python-dotenv==1.0.1
Pillow==10.4.0
numpy==1.26.4
altair==5.3.0
matplotlib==3.9.0
scikit-learn==1.5.0
wordcloud==1.9.3
# Optional:
# pytesseract==0.3.10
```

```bash
pip install -r requirements.txt
```

### Google Gemini API Key Setup

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey) and copy your API key
2. Create a `.env` file in the root of your project:

```
GEMINI_API_KEY="YOUR_API_KEY_HERE"
```

> ⚠️ Do NOT commit `.env` to GitHub.

---

## ▶️ Running the Application

```bash
streamlit run app.py
```

App launches at: [http://localhost:8501](http://localhost:8501)

> **Note**: On free tier, you may hit quota (error 429). Retry after 1–24 hours or minimize repeated submissions.

---

## 📘 Usage Guide

### 📥 Upload & Configure

* Upload ESG JSON or screenshot
* Upload CSV of raw metrics
* Select compliance frameworks (GRI, SASB, CSRD)
* Click **"Start ESG Analysis"**

### ✅ Compliance & Insights

* View:

  * Extracted KPIs
  * Visual breakdown (E/S/G)
  * Heatmap of missing disclosures
  * WordCloud of greenwashing triggers
  * Compliance benchmarking
  * Full AI-generated summary

### 📤 Export Report

* **Download JSON** – All analysis data
* **Download CSV** – Annotated KPIs
* **Download Markdown** – Audit-ready ESG summary

---

## 🧪 Sample Files (For Testing)

### `sample_esg_report.json`

```json
{
  "company_name": "EcoInnovate Solutions",
  "reporting_period": "2024",
  "narrative_summary": "EcoInnovate is deeply committed to sustainable practices...",
  "kpis": [
    {"metric": "GHG Emissions (Scope 1+2)", "value": "N/A", "description": "Calculating..."},
    {"metric": "Water Withdrawal (m³)", "value": "5,000 m³", "description": "Total water usage"},
    {"metric": "Employee Diversity (%)", "value": "We are increasing diversity", "description": "No numbers yet"}
  ]
}
```

### `sample_esg_raw_data.csv`

```csv
Date,Metric_Name,Value,Unit,Category,Source
2024-01-01,Electricity Consumption,10000,kWh,Environmental,Utility
2024-02-01,Water Usage,500,m3,Environmental,Facility
2024-03-01,Employee Count,110,count,Social,HR
```

---

## 🗂 Project Structure

```
esg-ai-checker/
├── app.py
├── ai_logic.py
├── validator.py
├── visualizer.py
├── utils.py
├── styling.py
├── requirements.txt
├── .env
└── README.md
```

---

## 🔮 Future Enhancements

* ✅ Full OCR (with pytesseract)
* 📊 Vision AI for chart audit
* 🔍 Granular compliance check with KPIs from real databases
* 📈 Time-series anomaly detection
* 🧠 User feedback loop for prompt optimization
* 🚀 One-click deployment to Streamlit Cloud

---

## 📄 License

MIT License. Free to use and modify.

---

## 🤝 Contributing

Pull requests, suggestions, and ideas are welcome!
Fork the repo or open an issue to collaborate.
