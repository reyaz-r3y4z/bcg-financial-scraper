import pandas as pd


FINANCIAL_METRICS = [
    "Total Revenue",
    "Net Income",
    "Total Assets",
    "Total Liabilities",
    "Cash Flow from Operating Activities",
]


def format_financial_value(value: float) -> str:
    """Format a financial value reported in USD millions."""
    return f"${value:,.0f} million"


def resolve_year(
    dataframe: pd.DataFrame,
    requested_years: list[int],
) -> int:
    """Use the requested year or default to the latest year."""
    available_years = sorted(
        dataframe["Fiscal Year"]
        .dropna()
        .astype(int)
        .unique()
    )

    if not available_years:
        raise ValueError(
            "No fiscal years are available."
        )

    if not requested_years:
        return available_years[-1]

    if len(requested_years) > 1:
        raise ValueError(
            "Please provide exactly one fiscal year."
        )

    fiscal_year = requested_years[0]

    if fiscal_year not in available_years:
        raise ValueError(
            f"Fiscal {fiscal_year} is unavailable. "
            f"Available years are {available_years}."
        )

    return fiscal_year


def validate_metric(
    dataframe: pd.DataFrame,
    metric: str | None,
) -> str:
    """Confirm that a selected metric exists."""
    if metric is None:
        raise ValueError(
            "Please specify revenue, net income, assets, "
            "liabilities or operating cash flow."
        )

    if metric not in dataframe.columns:
        raise ValueError(
            f"The metric '{metric}' is unavailable."
        )

    return metric


def handle_lookup(
    dataframe: pd.DataFrame,
    query_analysis: dict,
) -> str:
    """Answer a direct metric lookup."""
    companies = query_analysis["companies"]
    years = query_analysis["years"]

    metric = validate_metric(
        dataframe,
        query_analysis["metric"],
    )

    if len(companies) != 1:
        return (
            "Please specify exactly one company "
            "for a direct lookup."
        )

    company = companies[0]

    try:
        fiscal_year = resolve_year(
            dataframe,
            years,
        )
    except ValueError as error:
        return str(error)

    matching_rows = dataframe.loc[
        dataframe["Company"].eq(company)
        & dataframe["Fiscal Year"].eq(fiscal_year)
    ]

    if matching_rows.empty:
        return (
            f"No data is available for {company} "
            f"in fiscal {fiscal_year}."
        )

    value = matching_rows.iloc[0][metric]

    if pd.isna(value):
        return (
            f"{metric} is unavailable for "
            f"{company} in fiscal {fiscal_year}."
        )

    return (
        f"{company}'s {metric.lower()} in fiscal "
        f"{fiscal_year} was "
        f"{format_financial_value(value)}."
    )


def handle_growth(
    dataframe: pd.DataFrame,
    query_analysis: dict,
) -> str:
    """Calculate year-over-year growth."""
    companies = query_analysis["companies"]
    years = query_analysis["years"]

    metric = validate_metric(
        dataframe,
        query_analysis["metric"],
    )

    if len(companies) != 1:
        return (
            "Please specify exactly one company "
            "for a growth calculation."
        )

    company = companies[0]

    company_data = (
        dataframe.loc[
            dataframe["Company"].eq(company)
        ]
        .sort_values("Fiscal Year")
        .reset_index(drop=True)
    )

    try:
        fiscal_year = resolve_year(
            company_data,
            years,
        )
    except ValueError as error:
        return str(error)

    previous_year = fiscal_year - 1

    current_rows = company_data.loc[
        company_data["Fiscal Year"].eq(fiscal_year)
    ]

    previous_rows = company_data.loc[
        company_data["Fiscal Year"].eq(previous_year)
    ]

    if current_rows.empty or previous_rows.empty:
        return (
            f"Both fiscal {previous_year} and "
            f"{fiscal_year} are required."
        )

    current_value = current_rows.iloc[0][metric]
    previous_value = previous_rows.iloc[0][metric]

    if pd.isna(current_value) or pd.isna(previous_value):
        return (
            f"Insufficient {metric.lower()} data "
            "to calculate growth."
        )

    if previous_value == 0:
        return (
            "Growth cannot be calculated because "
            "the previous value was zero."
        )

    absolute_change = current_value - previous_value

    percentage_change = (
        absolute_change
        / abs(previous_value)
        * 100
    )

    if percentage_change > 0:
        direction = "increased"
    elif percentage_change < 0:
        direction = "decreased"
    else:
        direction = "was unchanged"

    return (
        f"{company}'s {metric.lower()} {direction} "
        f"from {format_financial_value(previous_value)} "
        f"in fiscal {previous_year} to "
        f"{format_financial_value(current_value)} "
        f"in fiscal {fiscal_year}. "
        f"The year-over-year change was "
        f"{percentage_change:.2f}%."
    )


def handle_trend(
    dataframe: pd.DataFrame,
    query_analysis: dict,
) -> str:
    """Describe a metric across multiple years."""
    companies = query_analysis["companies"]
    requested_years = query_analysis["years"]

    metric = validate_metric(
        dataframe,
        query_analysis["metric"],
    )

    if len(companies) != 1:
        return (
            "Please specify exactly one company "
            "for a trend analysis."
        )

    company = companies[0]

    trend_data = (
        dataframe.loc[
            dataframe["Company"].eq(company),
            ["Fiscal Year", metric],
        ]
        .dropna()
        .sort_values("Fiscal Year")
        .reset_index(drop=True)
    )

    if len(requested_years) >= 2:
        start_year = min(requested_years)
        end_year = max(requested_years)

        trend_data = trend_data.loc[
            trend_data["Fiscal Year"].between(
                start_year,
                end_year,
            )
        ]

    elif len(requested_years) == 1:
        trend_data = trend_data.loc[
            trend_data["Fiscal Year"].le(
                requested_years[0]
            )
        ]

    if len(trend_data) < 2:
        return (
            "At least two years are required "
            "for a trend analysis."
        )

    values_text = "; ".join(
        (
            f"{int(row['Fiscal Year'])}: "
            f"{format_financial_value(row[metric])}"
        )
        for _, row in trend_data.iterrows()
    )

    first_value = trend_data.iloc[0][metric]
    last_value = trend_data.iloc[-1][metric]

    first_year = int(
        trend_data.iloc[0]["Fiscal Year"]
    )
    last_year = int(
        trend_data.iloc[-1]["Fiscal Year"]
    )

    overall_change = last_value - first_value

    if first_value != 0:
        overall_percentage = (
            overall_change
            / abs(first_value)
            * 100
        )

        change_text = (
            f"{overall_percentage:.2f}%"
        )
    else:
        change_text = (
            "not calculable because the "
            "starting value was zero"
        )

    if overall_change > 0:
        direction = "increased"
    elif overall_change < 0:
        direction = "decreased"
    else:
        direction = "was unchanged"

    return (
        f"{company}'s {metric.lower()} trend was "
        f"{values_text}. Overall, it {direction} "
        f"from fiscal {first_year} to {last_year}. "
        f"The total percentage change was {change_text}."
    )


def handle_comparison(
    dataframe: pd.DataFrame,
    query_analysis: dict,
) -> str:
    """Compare one metric across companies."""
    companies = query_analysis["companies"]
    years = query_analysis["years"]

    metric = validate_metric(
        dataframe,
        query_analysis["metric"],
    )

    # No named companies means compare all companies.
    if not companies:
        companies = sorted(
            dataframe["Company"]
            .dropna()
            .unique()
            .tolist()
        )

    if len(companies) < 2:
        return (
            "Please specify at least two companies "
            "for a comparison."
        )

    try:
        fiscal_year = resolve_year(
            dataframe,
            years,
        )
    except ValueError as error:
        return str(error)

    comparison_data = dataframe.loc[
        dataframe["Company"].isin(companies)
        & dataframe["Fiscal Year"].eq(fiscal_year),
        ["Company", metric],
    ].dropna()

    if len(comparison_data) < 2:
        return (
            "Insufficient company data is available "
            "for this comparison."
        )

    comparison_data = comparison_data.sort_values(
        metric,
        ascending=False,
    ).reset_index(drop=True)

    values_text = "; ".join(
        (
            f"{row['Company']}: "
            f"{format_financial_value(row[metric])}"
        )
        for _, row in comparison_data.iterrows()
    )

    leader = comparison_data.iloc[0]
    second = comparison_data.iloc[1]

    difference = (
        leader[metric]
        - second[metric]
    )

    return (
        f"For fiscal {fiscal_year}, the "
        f"{metric.lower()} comparison was "
        f"{values_text}. "
        f"{leader['Company']} had the highest value, "
        f"exceeding {second['Company']} by "
        f"{format_financial_value(difference)}."
    )


def handle_extreme(
    dataframe: pd.DataFrame,
    query_analysis: dict,
    mode: str,
) -> str:
    """Find the highest or lowest company value."""
    years = query_analysis["years"]

    metric = validate_metric(
        dataframe,
        query_analysis["metric"],
    )

    try:
        fiscal_year = resolve_year(
            dataframe,
            years,
        )
    except ValueError as error:
        return str(error)

    year_data = dataframe.loc[
        dataframe["Fiscal Year"].eq(fiscal_year),
        ["Company", metric],
    ].dropna()

    if year_data.empty:
        return (
            f"No {metric.lower()} data is available "
            f"for fiscal {fiscal_year}."
        )

    if mode == "highest":
        selected_position = int(
            year_data[metric]
            .to_numpy()
            .argmax()
        )

    elif mode == "lowest":
        selected_position = int(
            year_data[metric]
            .to_numpy()
            .argmin()
        )

    else:
        raise ValueError(
            f"Unsupported extreme mode: {mode}"
        )

    selected_row = year_data.iloc[selected_position]

    selected_company = str(
        selected_row["Company"]
    )

    selected_value = float(
        selected_row[metric]
    )

    formatted_value = format_financial_value(
        selected_value
    )

    return (
        f"{selected_company} had the "
        f"{mode} {metric.lower()} in fiscal "
        f"{fiscal_year}, at "
        f"{formatted_value}."
    )

def handle_highest(
    dataframe: pd.DataFrame,
    query_analysis: dict,
) -> str:
    """Find the highest company value."""
    return handle_extreme(
        dataframe=dataframe,
        query_analysis=query_analysis,
        mode="highest",
    )


def handle_lowest(
    dataframe: pd.DataFrame,
    query_analysis: dict,
) -> str:
    """Find the lowest company value."""
    return handle_extreme(
        dataframe=dataframe,
        query_analysis=query_analysis,
        mode="lowest",
    )


def handle_summary(
    dataframe: pd.DataFrame,
    query_analysis: dict,
) -> str:
    """Provide a company financial summary."""
    companies = query_analysis["companies"]
    years = query_analysis["years"]

    if len(companies) != 1:
        return (
            "Please specify exactly one company "
            "for a financial summary."
        )

    company = companies[0]

    company_data = dataframe.loc[
        dataframe["Company"].eq(company)
    ]

    try:
        fiscal_year = resolve_year(
            company_data,
            years,
        )
    except ValueError as error:
        return str(error)

    matching_rows = company_data.loc[
        company_data["Fiscal Year"].eq(fiscal_year)
    ]

    if matching_rows.empty:
        return (
            f"No data is available for {company} "
            f"in fiscal {fiscal_year}."
        )

    row = matching_rows.iloc[0]

    values = {
        metric: row[metric]
        for metric in FINANCIAL_METRICS
    }

    net_margin = (
        values["Net Income"]
        / values["Total Revenue"]
        * 100
    )

    liabilities_to_assets = (
        values["Total Liabilities"]
        / values["Total Assets"]
        * 100
    )

    return (
        f"{company}'s fiscal {fiscal_year} summary: "
        f"revenue was "
        f"{format_financial_value(values['Total Revenue'])}; "
        f"net income was "
        f"{format_financial_value(values['Net Income'])}; "
        f"total assets were "
        f"{format_financial_value(values['Total Assets'])}; "
        f"total liabilities were "
        f"{format_financial_value(values['Total Liabilities'])}; "
        f"and operating cash flow was "
        f"{format_financial_value(values['Cash Flow from Operating Activities'])}. "
        f"Net margin was {net_margin:.2f}%, and liabilities "
        f"represented {liabilities_to_assets:.2f}% of assets."
    )


HANDLERS = {
    "lookup": handle_lookup,
    "growth": handle_growth,
    "trend": handle_trend,
    "comparison": handle_comparison,
    "highest": handle_highest,
    "lowest": handle_lowest,
    "summary": handle_summary,
}


def dispatch_query(
    dataframe: pd.DataFrame,
    query_analysis: dict,
) -> str:
    """Send a structured query to the correct handler."""
    intent = query_analysis["intent"]

    handler = HANDLERS.get(intent)

    if handler is None:
        return (
            "I could not determine how to answer that "
            "question. Try asking about a company, year "
            "and financial metric."
        )

    try:
        return handler(
            dataframe=dataframe,
            query_analysis=query_analysis,
        )
    except ValueError as error:
        return str(error)
    except Exception:
        return (
            "An unexpected error occurred while "
            "processing the financial question."
        )