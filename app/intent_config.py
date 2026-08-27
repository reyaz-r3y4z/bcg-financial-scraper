INTENTS = {
    "lookup": {
        "description": (
            "Retrieve one financial metric for one company "
            "and a specific fiscal year."
        ),
        "examples": [
            "What was Apple's revenue in 2025?",
            "How much net income did Tesla report in 2024?",
            "Tell me Microsoft's total assets in 2023.",
            "What were Apple's liabilities in 2024?",
            "How much operating cash flow did Microsoft generate in 2025?",
            "Give me Tesla's revenue for 2023.",
            "What profit did Apple report in 2025?",
            "Find Microsoft's cash flow from operations in 2024.",
        ],
    },

    "growth": {
        "description": (
            "Calculate the year-over-year increase or decrease "
            "in a financial metric for a company."
        ),
        "examples": [
            "How much did Apple's revenue grow in 2025?",
            "How did Tesla's net income change in 2024?",
            "What was Microsoft's asset growth in 2025?",
            "Did Apple's operating cash flow increase or decrease?",
            "Calculate Tesla's revenue growth from the previous year.",
            "What was the percentage change in Microsoft liabilities?",
            "How much did Apple's profit improve in 2025?",
            "Did Tesla's cash from operations decline in 2025?",
        ],
    },

    "trend": {
        "description": (
            "Show how one financial metric changed across "
            "multiple fiscal years for one company."
        ),
        "examples": [
            "Show Apple's revenue trend from 2023 to 2025.",
            "How has Tesla's net income changed over time?",
            "Give me Microsoft's three-year asset trend.",
            "Show the history of Apple's operating cash flow.",
            "How did Tesla's liabilities develop across the three years?",
            "Display Microsoft's revenue over time.",
            "What is the trend in Apple's profit?",
            "Track Tesla's total assets from 2023 through 2025.",
        ],
    },

    "comparison": {
        "description": (
            "Compare the same financial metric across two or "
            "more companies for a specified year or period."
        ),
        "examples": [
            "Compare Apple and Microsoft revenue in 2025.",
            "How does Tesla's net income compare with Apple's?",
            "Was Apple's revenue higher than Microsoft's?",
            "What is the difference between Tesla and Microsoft assets?",
            "Compare operating cash flow for all three companies.",
            "Which had higher net income, Tesla or Apple?",
            "Show Apple and Microsoft liabilities side by side.",
            "Compare the revenue performance of Apple and Tesla.",
        ],
    },

    "highest": {
        "description": (
            "Find the company with the maximum value or strongest "
            "growth for a financial metric."
        ),
        "examples": [
            "Which company had the highest revenue in 2025?",
            "Who reported the greatest net income in 2024?",
            "Which business had the largest total assets?",
            "Who generated the most operating cash flow in 2025?",
            "Which company had the strongest revenue growth?",
            "What company reported the highest liabilities in 2024?",
            "Who achieved the best profit growth in 2025?",
            "Which company produced the most cash from operations?",
        ],
    },

    "lowest": {
        "description": (
            "Find the company with the minimum value, weakest "
            "growth or largest decline for a financial metric."
        ),
        "examples": [
            "Which company had the lowest revenue in 2025?",
            "Who reported the smallest net income in 2024?",
            "Which business had the fewest total assets?",
            "Who generated the least operating cash flow?",
            "Which company had the weakest revenue growth?",
            "What company had the lowest liabilities in 2025?",
            "Who experienced the largest profit decline?",
            "Which company produced the least cash from operations?",
        ],
    },

    "summary": {
        "description": (
            "Provide a concise overview of several financial "
            "metrics for one company and period."
        ),
        "examples": [
            "Give me a financial summary of Apple in 2025.",
            "Summarize Microsoft's performance for 2024.",
            "Provide an overview of Tesla's financial results.",
            "How did Apple perform financially in 2025?",
            "Tell me about Microsoft's financial position.",
            "Summarize Tesla's revenue, profit and cash flow.",
            "Give me a quick overview of Apple's financial health.",
            "Explain Microsoft's key financial results for 2023.",
        ],
    },
}

SUPPORTED_INTENTS = tuple(INTENTS.keys())