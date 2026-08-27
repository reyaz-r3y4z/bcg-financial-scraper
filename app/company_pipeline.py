from pathlib import Path

import pandas as pd

from app.company_config import COMPANY_CONFIGS
from app.statement_extractor import (
    extract_complete_statement,
    select_financial_metrics,
)


def get_metric_value(
    metrics_df: pd.DataFrame,
    metric_name: str,
    fiscal_year: int,
):
    """Return one financial metric for one fiscal year."""
    matching_rows = metrics_df.loc[
        metrics_df["Metric"].eq(metric_name)
    ]

    if len(matching_rows) != 1:
        raise ValueError(
            f"Expected one row for '{metric_name}', "
            f"but found {len(matching_rows)}"
        )

    year_column = str(fiscal_year)

    if year_column not in metrics_df.columns:
        raise ValueError(
            f"Year {fiscal_year} is unavailable "
            f"for '{metric_name}'"
        )

    return matching_rows.iloc[0][year_column]


def extract_company_financials(
    pdf_path: Path,
    company: str,
    fiscal_year: int,
) -> pd.DataFrame:
    """Extract the five required metrics from one company 10-K."""
    if company not in COMPANY_CONFIGS:
        raise ValueError(
            f"No extraction configuration exists for {company}"
        )

    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF does not exist: {pdf_path}"
        )

    config = COMPANY_CONFIGS[company]

    income_years = [
        fiscal_year,
        fiscal_year - 1,
        fiscal_year - 2,
    ]

    balance_years = [
        fiscal_year,
        fiscal_year - 1,
    ]

    # Income statement
    income_config = config["income_statement"]

    income_statement_df = extract_complete_statement(
        pdf_path=pdf_path,
        heading=income_config["heading"],
        required_phrases=income_config[
            "required_phrases"
        ],
        years=income_years,
    )

    income_metrics_df = select_financial_metrics(
        statement_df=income_statement_df,
        metric_labels={
            "Total Revenue":
                income_config["revenue_label"],
            "Net Income":
                income_config["net_income_label"],
        },
    )

    # Balance sheet
    balance_config = config["balance_sheet"]

    balance_sheet_df = extract_complete_statement(
        pdf_path=pdf_path,
        heading=balance_config["heading"],
        required_phrases=balance_config[
            "required_phrases"
        ],
        years=balance_years,
    )

    balance_metrics_df = select_financial_metrics(
        statement_df=balance_sheet_df,
        metric_labels={
            "Total Assets":
                balance_config["assets_label"],
            "Total Liabilities":
                balance_config["liabilities_label"],
        },
    )

    # Cash-flow statement
    cash_config = config["cash_flow_statement"]

    cash_flow_df = extract_complete_statement(
        pdf_path=pdf_path,
        heading=cash_config["heading"],
        required_phrases=cash_config[
            "required_phrases"
        ],
        years=income_years,
    )

    cash_flow_metrics_df = select_financial_metrics(
        statement_df=cash_flow_df,
        metric_labels={
            "Cash Flow from Operating Activities":
                cash_config[
                    "operating_cash_flow_label"
                ],
        },
    )

    return pd.DataFrame(
        [
            {
                "Company": company,
                "Fiscal Year": fiscal_year,
                "Total Revenue": get_metric_value(
                    income_metrics_df,
                    "Total Revenue",
                    fiscal_year,
                ),
                "Net Income": get_metric_value(
                    income_metrics_df,
                    "Net Income",
                    fiscal_year,
                ),
                "Total Assets": get_metric_value(
                    balance_metrics_df,
                    "Total Assets",
                    fiscal_year,
                ),
                "Total Liabilities": get_metric_value(
                    balance_metrics_df,
                    "Total Liabilities",
                    fiscal_year,
                ),
                "Cash Flow from Operating Activities":
                    get_metric_value(
                        cash_flow_metrics_df,
                        "Cash Flow from Operating Activities",
                        fiscal_year,
                    ),
                "Units": "USD millions",
                "Source File": pdf_path.name,
            }
        ]
    )