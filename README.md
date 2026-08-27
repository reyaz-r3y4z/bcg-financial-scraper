# BCG Financial Data Scraper and Chatbot

A Python portfolio project that extracts financial information from Apple,
Microsoft, and Tesla Form 10-K reports, analyzes year-over-year trends, and
answers financial questions through a semantic command-line chatbot.

## Features

- Locate Part II, Item 8 in local 10-K PDF files
- Extract financial-statement tables with `pdfplumber` and `pypdf`
- Standardize revenue, net income, assets, liabilities, and operating cash flow
- Calculate company-level year-over-year trends with pandas
- Classify natural-language intent with a pretrained Sentence Transformer
- Answer lookup, growth, trend, comparison, highest, lowest, and summary queries
- Continue the chatbot conversation until the user enters `No Q`

## Project structure

```text
app/             Extraction, semantic routing, handlers, and chatbot CLI
data/raw/        Local 10-K PDFs (ignored by Git)
data/processed/  Validated chatbot dataset
notebooks/       Extraction and stakeholder-analysis notebooks
tests/           Manual end-to-end chatbot checks
```

## Setup

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run the chatbot

```powershell
python -m app.cli
```

The first run downloads the `sentence-transformers/all-MiniLM-L6-v2` model.

## Run the manual test

```powershell
python -m tests.manual_chatbot_test
```

## Data notes

- Financial values are reported in USD millions.
- Source PDFs are excluded from Git because of their size.
- The local file named `10-K Microsoft 2022.pdf` contains Microsoft's fiscal
  2025 Form 10-K; this mismatch is documented in the processed dataset.

## Current status

The PDF extraction, analysis notebook, semantic intent router, seven query
handlers, and interactive command-line chatbot are implemented.
