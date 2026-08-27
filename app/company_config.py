COMPANY_CONFIGS = {
    "Tesla": {
        "income_statement": {
            "heading": "CONSOLIDATED STATEMENTS OF OPERATIONS",
            "required_phrases": [
                "total revenues",
                "income from operations",
                "net income",
            ],
            "revenue_label": "Total revenues",
            "net_income_label": "Net income",
        },
        "balance_sheet": {
            "heading": "CONSOLIDATED BALANCE SHEETS",
            "required_phrases": [
                "total assets",
                "total liabilities",
            ],
            "assets_label": "Total assets",
            "liabilities_label": "Total liabilities",
        },
        "cash_flow_statement": {
            "heading": "CONSOLIDATED STATEMENTS OF CASH FLOWS",
            "required_phrases": [
                "operating activities",
                "investing activities",
                "financing activities",
            ],
            "operating_cash_flow_label":
                "Net cash provided by operating activities",
        },
    },

    "Microsoft": {
        "income_statement": {
            "heading": "INCOME STATEMENTS",
            "required_phrases": [
                "total revenue",
                "operating income",
                "net income",
            ],
            "revenue_label": "Total revenue",
            "net_income_label": "Net income",
        },
        "balance_sheet": {
            "heading": "BALANCE SHEETS",
            "required_phrases": [
                "total assets",
                "total liabilities",
            ],
            "assets_label": "Total assets",
            "liabilities_label": "Total liabilities",
        },
        "cash_flow_statement": {
            "heading": "CASH FLOWS STATEMENTS",
            "required_phrases": [
                "operations",
                "financing",
                "investing",
            ],
            "operating_cash_flow_label":
                "Net cash from operations",
        },
    },
}