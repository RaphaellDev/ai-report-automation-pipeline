# AI Report Automation Pipeline

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-Async-2EAD33?style=flat-square&logo=playwright&logoColor=white)
![Gemini API](https://img.shields.io/badge/Google%20Gemini-2.5%20Flash-4285F4?style=flat-square&logo=google&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-ETL-150458?style=flat-square&logo=pandas&logoColor=white)
![OpenPyXL](https://img.shields.io/badge/OpenPyXL-Styled%20Excel-217346?style=flat-square&logo=microsoftexcel&logoColor=white)

An end-to-end Python automation suite that combines asynchronous browser data collection (**Playwright**), structured AI analysis (**Google Gemini API**), tabular data transformation (**Pandas**), and presentation-ready Excel report generation (**OpenPyXL**).

---

## Architecture

```mermaid
flowchart LR
    A[Web Feed / Raw JSON] --> B[Playwright Async Collector]
    B --> C[Google Gemini API]
    C --> D[Structured JSON Rankings & Summaries]
    A --> E[Pandas ETL Processor]
    E --> F[Normalized CSV]
    F --> G[OpenPyXL Report Styler]
    G --> H[Color-Coded .xlsx Report]
```

## Project Structure

```text
ai-report-automation-pipeline/
├── src/
│   ├── news_collector_ai.py       # Async Playwright feed collector + Gemini JSON ranking
│   ├── news_summarizer_ai.py      # Headline scraper + Gemini executive summary
│   ├── data_processor.py          # Pandas ETL: currency cleanup, stock normalization & tiering
│   ├── excel_report_generator.py  # OpenPyXL conditional styling, currency formats & auto-width
│   └── verify_gemini_api.py       # Lightweight Gemini API connectivity check
├── sample_data/
│   └── sample_catalog.json        # Sample dataset for local ETL & Excel testing
├── .env.example                   # Environment variable template (no real keys)
├── .gitignore
├── requirements.txt
└── README.md
```

## Tech Stack

- **Browser Automation:** `playwright` (async API) + `playwright-stealth`
- **AI & Structured Outputs:** `google-genai` (`gemini-2.5-flash` with JSON MIME output)
- **Data Engineering:** `pandas` for cleaning, normalization, and categorization
- **Reporting:** `openpyxl` for styled `.xlsx` workbooks with conditional pastel shading
- **Configuration:** `python-dotenv` for secure local environment variable management

## Quick Start

### 1. Clone and set up a virtual environment

```bash
git clone https://github.com/RaphaellDev/ai-report-automation-pipeline.git
cd ai-report-automation-pipeline

python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
playwright install chromium
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and add your `GEMINI_API_KEY`.

### 3. Run the pipelines

**Verify Gemini API connectivity:**
```bash
python src/verify_gemini_api.py
```

**Run the AI News Collector & Ranking pipeline:**
```bash
python src/news_collector_ai.py
```

**Run the Headline Executive Summarizer:**
```bash
python src/news_summarizer_ai.py
```

**Run the Pandas ETL + Styled Excel Report pipeline (works offline with sample data):**
```bash
python src/data_processor.py --input sample_data/sample_catalog.json --output processed_catalog.csv
python src/excel_report_generator.py --input processed_catalog.csv --output styled_catalog_report.xlsx
```

## Security Practices

- API keys are loaded strictly from environment variables via `.env` (excluded in `.gitignore`).
- No hardcoded secrets, cookies, personal logs, or private client datasets are stored in this repository.

## Author

**Raphaell Morais** — IT Support, Python Automation & Web Developer  
GitHub: [@RaphaellDev](https://github.com/RaphaellDev)
