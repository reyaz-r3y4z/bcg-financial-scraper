from pathlib import Path
import re

import pandas as pd
import pdfplumber


def normalize_text(value) -> str:
    """Normalize whitespace from extracted PDF text."""
    return " ".join(str(value or "").split())


def find_statement_pages(
    pdf_path: Path,
    heading: str,
    required_phrases: list[str],
) -> list[int]:
    """Find pages containing a statement heading and its identifying phrases."""
    matching_pages = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            page_text = normalize_text(page.extract_text()).lower()

            contains_heading = heading.lower() in page_text

            contains_required_phrases = all(
                phrase.lower() in page_text
                for phrase in required_phrases
            )

            if contains_heading and contains_required_phrases:
                matching_pages.append(page_number)

    return matching_pages


def extract_tables_from_page(
    pdf_path: Path,
    page_number: int,
) -> list[pd.DataFrame]:
    """Extract every detected table from one PDF page."""
    extracted_dataframes = []

    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[page_number - 1]

        for raw_table in page.extract_tables():
            if not raw_table:
                continue

            dataframe = pd.DataFrame(raw_table)
            dataframe = dataframe.fillna("")

            dataframe = dataframe.map(normalize_text)

            # Remove empty rows.
            dataframe = dataframe.loc[
                ~(dataframe == "").all(axis=1)
            ]

            # Remove empty columns.
            dataframe = dataframe.loc[
                :,
                ~(dataframe == "").all(axis=0),
            ]

            dataframe = dataframe.reset_index(drop=True)
            extracted_dataframes.append(dataframe)

    return extracted_dataframes


def parse_financial_number(value):
    """Convert a PDF financial value into a Python number."""
    if pd.isna(value):
        return None

    text = normalize_text(value)

    if not text or text == "$":
        return None

    text = text.replace(",", "").replace("$", "")

    is_negative = text.startswith("(") and text.endswith(")")
    text = text.strip("()")

    if not re.fullmatch(r"-?\d+(?:\.\d+)?", text):
        return None

    number = float(text)

    if number.is_integer():
        number = int(number)

    return -number if is_negative else number


def reframe_financial_table(
    raw_dataframe: pd.DataFrame,
    years: list[int],
) -> pd.DataFrame:
    """
    Reframe a PDF table into:

    Line Item | year | year | year
    """
    reframed_rows = []

    for _, row in raw_dataframe.iterrows():
        line_item = normalize_text(row.iloc[0])

        numeric_values = []

        for cell in row.iloc[1:]:
            parsed_value = parse_financial_number(cell)

            if parsed_value is not None:
                numeric_values.append(parsed_value)

        # Ensure every row has one position for each year.
        numeric_values = (
            numeric_values[: len(years)]
            + [None] * max(0, len(years) - len(numeric_values))
        )

        reframed_row = {"Line Item": line_item}

        for year, value in zip(years, numeric_values):
            reframed_row[str(year)] = value

        reframed_rows.append(reframed_row)

    return pd.DataFrame(reframed_rows)


def extract_single_page_statement(
    pdf_path: Path,
    heading: str,
    required_phrases: list[str],
    years: list[int],
    table_number: int = 0,
) -> pd.DataFrame:
    """Find, extract and reframe a single-page financial statement."""
    statement_pages = find_statement_pages(
        pdf_path=pdf_path,
        heading=heading,
        required_phrases=required_phrases,
    )

    if len(statement_pages) != 1:
        raise ValueError(
            f"Expected one page for '{heading}', "
            f"but found {statement_pages}"
        )

    extracted_tables = extract_tables_from_page(
        pdf_path=pdf_path,
        page_number=statement_pages[0],
    )

    if not extracted_tables:
        raise ValueError(
            f"No tables were detected for '{heading}'"
        )

    if table_number >= len(extracted_tables):
        raise IndexError(
            f"Table {table_number} does not exist. "
            f"Detected {len(extracted_tables)} table(s)."
        )

    return reframe_financial_table(
        raw_dataframe=extracted_tables[table_number],
        years=years,
    )


def select_financial_metrics(
    statement_df: pd.DataFrame,
    metric_labels: dict[str, str],
) -> pd.DataFrame:
    """
    Select required rows from a reframed financial statement.

    metric_labels format:
    {
        "standard_metric_name": "reported PDF label"
    }
    """
    selected_rows = []

    normalized_line_items = (
        statement_df["Line Item"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    for metric_name, reported_label in metric_labels.items():
        matching_rows = statement_df.loc[
            normalized_line_items.eq(reported_label.strip().lower())
        ]

        if matching_rows.empty:
            raise ValueError(
                f"Could not find '{reported_label}' "
                f"for metric '{metric_name}'"
            )

        if len(matching_rows) > 1:
            raise ValueError(
                f"Found multiple rows for '{reported_label}'"
            )

        selected_row = matching_rows.iloc[0].copy()
        selected_row["Metric"] = metric_name
        selected_row["Reported Label"] = selected_row["Line Item"]

        selected_rows.append(selected_row)

    result = pd.DataFrame(selected_rows)

    year_columns = [
        column
        for column in statement_df.columns
        if column != "Line Item"
    ]

    return result[
        ["Metric", "Reported Label", *year_columns]
    ].reset_index(drop=True)


def combine_extracted_tables(
    extracted_tables: list[pd.DataFrame],
) -> pd.DataFrame:
    """Combine multiple table fragments from the same statement page."""
    if not extracted_tables:
        raise ValueError("No tables were supplied for combination")

    combined_df = pd.concat(
        extracted_tables,
        ignore_index=True,
        sort=False,
    )

    combined_df = combined_df.fillna("")

    # Ensure the columns are consistently numbered.
    combined_df.columns = pd.RangeIndex(combined_df.shape[1])

    return combined_df

def extract_complete_statement(
    pdf_path: Path,
    heading: str,
    required_phrases: list[str],
    years: list[int],
) -> pd.DataFrame:
    """
    Find a statement page, combine all table fragments,
    and return one reframed dataframe.
    """
    statement_pages = find_statement_pages(
        pdf_path=pdf_path,
        heading=heading,
        required_phrases=required_phrases,
    )

    if len(statement_pages) != 1:
        raise ValueError(
            f"Expected one page for '{heading}', "
            f"but found {statement_pages}"
        )

    extracted_tables = extract_tables_from_page(
        pdf_path=pdf_path,
        page_number=statement_pages[0],
    )

    combined_raw_df = combine_extracted_tables(
        extracted_tables
    )

    return reframe_financial_table(
        raw_dataframe=combined_raw_df,
        years=years,
    )