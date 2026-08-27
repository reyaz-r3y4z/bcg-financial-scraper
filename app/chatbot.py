from pathlib import Path
import re
import pandas as pd
import unicodedata


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "expected_financials_test.csv"
)


METRIC_COLUMNS = {
    "revenue": "Total Revenue",
    "total revenue": "Total Revenue",
    "net income": "Net Income",
    "assets": "Total Assets",
    "total assets": "Total Assets",
    "liabilities": "Total Liabilities",
    "total liabilities": "Total Liabilities",
    "operating cash flow":
        "Cash Flow from Operating Activities",
    "cash flow from operating activities":
        "Cash Flow from Operating Activities",
}


VALID_COMPANIES = {
    "apple": "Apple",
    "microsoft": "Microsoft",
    "tesla": "Tesla",
}


def load_financial_data() -> pd.DataFrame:
    """Load and validate the chatbot's financial dataset."""
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Financial dataset not found: {DATA_PATH}"
        )

    dataframe = pd.read_csv(DATA_PATH)

    required_columns = [
        "Company",
        "Fiscal Year",
        "Total Revenue",
        "Net Income",
        "Total Assets",
        "Total Liabilities",
        "Cash Flow from Operating Activities",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in dataframe.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    return dataframe.sort_values(
        ["Company", "Fiscal Year"]
    ).reset_index(drop=True)

def get_financial_metric(
    dataframe: pd.DataFrame,
    company: str,
    fiscal_year: int,
    metric: str,
) -> float:
    """Retrieve one financial metric for a company and year."""
    normalized_company = company.strip().lower()
    normalized_metric = metric.strip().lower()

    if normalized_company not in VALID_COMPANIES:
        raise ValueError(
            f"Unsupported company: {company}"
        )

    if normalized_metric not in METRIC_COLUMNS:
        raise ValueError(
            f"Unsupported metric: {metric}"
        )

    company_name = VALID_COMPANIES[normalized_company]
    metric_column = METRIC_COLUMNS[normalized_metric]

    matching_rows = dataframe.loc[
        dataframe["Company"].eq(company_name)
        & dataframe["Fiscal Year"].eq(fiscal_year)
    ]

    if matching_rows.empty:
        raise ValueError(
            f"No data found for {company_name} in {fiscal_year}"
        )

    if len(matching_rows) > 1:
        raise ValueError(
            f"Multiple records found for {company_name} in {fiscal_year}"
        )

    return matching_rows.iloc[0][metric_column]

def parse_lookup_query(user_query: str) -> dict:
    """Extract the company, year and metric from a user question."""
    normalized_query = " ".join(
        user_query.lower().strip().split()
    )

    company = None

    for company_key, company_name in VALID_COMPANIES.items():
        if company_key in normalized_query:
            company = company_name
            break

    year_match = re.search(
        r"\b(2023|2024|2025)\b",
        normalized_query,
    )

    fiscal_year = (
        int(year_match.group(1))
        if year_match
        else None
    )

    metric = None

    # Check longer phrases first.
    metric_phrases = sorted(
        METRIC_COLUMNS,
        key=len,
        reverse=True,
    )

    for metric_phrase in metric_phrases:
        if metric_phrase in normalized_query:
            metric = metric_phrase
            break

    if company is None:
        raise ValueError(
            "Please include Apple, Microsoft or Tesla."
        )

    if fiscal_year is None:
        raise ValueError(
            "Please include 2023, 2024 or 2025."
        )

    if metric is None:
        raise ValueError(
            "Please ask about revenue, net income, assets, "
            "liabilities or operating cash flow."
        )

    return {
        "company": company,
        "fiscal_year": fiscal_year,
        "metric": metric,
    }

def answer_lookup_query(
    dataframe: pd.DataFrame,
    user_query: str,
) -> str:
    """Parse a lookup question and return a formatted answer."""
    parsed_query = parse_lookup_query(user_query)

    company = parsed_query["company"]
    fiscal_year = parsed_query["fiscal_year"]
    metric_phrase = parsed_query["metric"]

    value = get_financial_metric(
        dataframe=dataframe,
        company=company,
        fiscal_year=fiscal_year,
        metric=metric_phrase,
    )

    metric_column = METRIC_COLUMNS[metric_phrase]

    return (
        f"{company}'s {metric_column.lower()} "
        f"in fiscal {fiscal_year} was "
        f"${value:,.0f} million."
    )

def run_chatbot() -> None:
    """Run the chatbot until the user enters 'No Q'."""
    dataframe = load_financial_data()

    print("=" * 65)
    print("Financial Analysis Chatbot")
    print("=" * 65)
    print(
        "Ask about Apple, Microsoft or Tesla "
        "for fiscal years 2023-2025."
    )
    print(
        "Supported metrics: revenue, net income, assets, "
        "liabilities and operating cash flow."
    )
    print("Enter 'No Q' when you want to exit.")
    print()

    while True:
        user_query = input("You: ").strip()

        if user_query.lower() == "no q":
            print(
                "Chatbot: Thank you. "
                "The financial chatbot is now closing."
            )
            break

        if not user_query:
            print(
                "Chatbot: Please enter a question, "
                "or enter 'No Q' to exit."
            )
            continue

        try:
            response = answer_lookup_query(
                dataframe=dataframe,
                user_query=user_query,
            )

        except ValueError as error:
            response = (
                f"I could not answer that question. {error}"
            )

        except Exception:
            response = (
                "An unexpected error occurred while processing "
                "the question."
            )

        print(f"Chatbot: {response}")
        print()

if __name__ == "__main__":
    run_chatbot()

def normalize_text(value: str) -> str:
    """
    Convert user input into a consistent searchable format.

    Examples:
        "APPLE'S Revenue!" -> "apple revenue"
        "  Microsoft   NET Income " -> "microsoft net income"
    """
    text = unicodedata.normalize(
        "NFKC",
        str(value),
    )

    # Case-insensitive normalization is stronger than lower().
    text = text.casefold()

    # Normalize different apostrophe characters.
    text = text.replace("’", "'")
    text = text.replace("`", "'")

    # Remove English possessives:
    # "apple's" becomes "apple".
    text = re.sub(
        r"\b([a-z0-9]+)'s\b",
        r"\1",
        text,
    )

    # Replace punctuation with spaces while keeping numbers.
    text = re.sub(
        r"[^a-z0-9.%]+",
        " ",
        text,
    )

    # Replace repeated whitespace with one space.
    text = re.sub(
        r"\s+",
        " ",
        text,
    )

    return text.strip()