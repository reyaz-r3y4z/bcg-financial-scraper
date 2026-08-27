from app.chatbot import load_financial_data
from app.query_handlers import dispatch_query
from app.semantic_router import SemanticIntentRouter


def main() -> None:
    """Run one end-to-end example for every supported intent."""
    dataframe = load_financial_data()
    router = SemanticIntentRouter()

    test_questions = [
        "What was Apple's revenue in 2025?",
        "How much did Tesla's profit change in 2024?",
        "Show Microsoft's operating cash flow trend.",
        "Compare Apple and Microsoft revenue in 2025.",
        "Which company had the highest net income in 2025?",
        "Which company had the lowest revenue in 2024?",
        "Give me a financial summary of Tesla in 2024.",
    ]

    for number, question in enumerate(test_questions, start=1):
        analysis = router.analyze_query(
            user_query=question,
            dataframe=dataframe,
        )

        response = dispatch_query(
            dataframe=dataframe,
            query_analysis=analysis,
        )

        print(f"\n{number}. User: {question}")
        print(
            f"   Intent: {analysis['intent']} "
            f"({analysis['intent_confidence']:.3f})"
        )
        print(f"   Chatbot: {response}")


if __name__ == "__main__":
    main()
