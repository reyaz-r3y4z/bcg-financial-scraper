from app.chatbot import (
    load_financial_data,
    normalize_text,
)
from app.query_handlers import dispatch_query
from app.semantic_router import SemanticIntentRouter


def run_chatbot() -> None:
    """Run the semantic financial chatbot."""
    print("Loading financial data...")
    dataframe = load_financial_data()

    router = SemanticIntentRouter()

    print()
    print("=" * 70)
    print("Financial Analysis Chatbot")
    print("=" * 70)
    print(
        "Ask questions about Apple, Microsoft and Tesla "
        "for fiscal years 2023-2025."
    )
    print()
    print("Examples:")
    print("- What was Apple's revenue in 2025?")
    print("- How much did Tesla's profit change in 2024?")
    print("- Show Microsoft's operating cash flow trend.")
    print("- Compare Apple and Microsoft revenue in 2025.")
    print("- Which company had the highest net income in 2025?")
    print("- Give me a financial summary of Tesla in 2024.")
    print()
    print("Enter 'No Q' to exit.")
    print("=" * 70)

    while True:
        print()
        user_query = input("You: ").strip()

        normalized_query = normalize_text(
            user_query
        )

        if normalized_query in {
            "no q",
            "noq",
            "quit",
            "exit",
        }:
            print(
                "Chatbot: Thank you. "
                "The chatbot is now closing."
            )
            break

        if not normalized_query:
            print(
                "Chatbot: Please enter a question "
                "or enter 'No Q' to exit."
            )
            continue

        try:
            analysis = router.analyze_query(
                user_query=user_query,
                dataframe=dataframe,
            )

            if analysis["intent"] == "unknown":
                response = (
                    "I could not understand the type of "
                    "financial question. Please rephrase it."
                )
            else:
                response = dispatch_query(
                    dataframe=dataframe,
                    query_analysis=analysis,
                )

            print(f"Chatbot: {response}")

            # Temporary development information.
            print(
                f"[Detected intent: {analysis['intent']} | "
                f"Confidence: "
                f"{analysis['intent_confidence']:.3f}]"
            )

        except Exception as error:
            print(
                "Chatbot: An error occurred while "
                "processing the question."
            )

            # Keep this during development.
            print(
                f"[Development error: {error}]"
            )


if __name__ == "__main__":
    run_chatbot()