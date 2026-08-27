from sentence_transformers import SentenceTransformer
import pandas as pd
from app.chatbot import normalize_text
import re
from app.intent_config import INTENTS

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"





class SemanticIntentRouter:
    """Classify questions by comparing semantic embeddings."""

    def __init__(self) -> None:
        print("Loading semantic model...")

        self.model = SentenceTransformer(MODEL_NAME)

        self.example_texts = []
        self.example_intents = []

        for intent, intent_config in INTENTS.items():
            reference_texts = [
                intent_config["description"],
                *intent_config["examples"],
            ]

            for reference_text in reference_texts:
                self.example_texts.append(
                    normalize_text(reference_text)
                )
                self.example_intents.append(intent)

        self.example_embeddings = self.model.encode(
            self.example_texts,
            convert_to_tensor=True,
        )

        print("Semantic model loaded.")

    def classify(
        self,
        user_query: str,
        confidence_threshold: float = 0.35,
    ) -> dict:
        """Return the most semantically similar intent."""
        normalized_query = normalize_text(user_query)

        query_embedding = self.model.encode(
            normalized_query,
            convert_to_tensor=True,
        )

        similarities = self.model.similarity(
            query_embedding,
            self.example_embeddings,
        )[0]

        best_index = int(similarities.argmax())
        best_score = float(similarities[best_index])

        best_intent = self.example_intents[best_index]
        matched_example = self.example_texts[best_index]

        if best_score < confidence_threshold:
            best_intent = "unknown"

        return {
            "intent": best_intent,
            "confidence": round(best_score, 3),
            "matched_example": matched_example,
            "normalized_query": normalized_query,
        }
    def match_metric(
        self,
        user_query: str,
        metric_columns: list[str],
        confidence_threshold: float = 0.25,
    ) -> dict:
        """
        Semantically match a question to one dataframe metric column.
        """
        normalized_query = normalize_text(user_query)

        normalized_metrics = [
            normalize_text(column)
            for column in metric_columns
        ]

        query_embedding = self.model.encode(
            normalized_query,
            convert_to_tensor=True,
        )

        metric_embeddings = self.model.encode(
            normalized_metrics,
            convert_to_tensor=True,
        )

        similarities = self.model.similarity(
            query_embedding,
            metric_embeddings,
        )[0]

        best_index = int(similarities.argmax())
        best_score = float(similarities[best_index])

        if best_score < confidence_threshold:
            return {
                "metric": None,
                "confidence": round(best_score, 3),
            }

        return {
            "metric": metric_columns[best_index],
            "confidence": round(best_score, 3),
        }
    def analyze_query(
        self,
        user_query: str,
        dataframe: pd.DataFrame,
    ) -> dict:
        """
        Convert a natural-language question into structured data.
        """
        normalized_query = normalize_text(user_query)

        # 1. Detect intent semantically.
        intent_result = self.classify(user_query)

        # 2. Obtain valid companies directly from the dataframe.
        available_companies = (
            dataframe["Company"]
            .dropna()
            .unique()
            .tolist()
        )

        companies = []

        for company in available_companies:
            normalized_company = normalize_text(company)

            if re.search(
                rf"\b{re.escape(normalized_company)}\b",
                normalized_query,
            ):
                companies.append(company)

        # 3. Extract years and validate them against the dataframe.
        available_years = set(
            dataframe["Fiscal Year"]
            .dropna()
            .astype(int)
            .tolist()
        )

        mentioned_years = [
            int(year)
            for year in re.findall(
                r"\b20\d{2}\b",
                normalized_query,
            )
        ]

        valid_years = [
            year
            for year in mentioned_years
            if year in available_years
        ]

        # Remove duplicates while retaining order.
        valid_years = list(dict.fromkeys(valid_years))

        # 4. Obtain metric candidates from numeric dataframe columns.
        excluded_columns = {
            "Company",
            "Fiscal Year",
            "Units",
            "Source File",
            "Source Note",
        }
        metric_columns = [
            column
            for column in dataframe.columns
            if column not in excluded_columns
            and pd.api.types.is_numeric_dtype(
                dataframe[column]
            )
        ]

        metric_result = self.match_metric(
            user_query=user_query,
            metric_columns=metric_columns,
        )

        return {
            "original_query": user_query,
            "normalized_query": normalized_query,
            "intent": intent_result["intent"],
            "intent_confidence":
                intent_result["confidence"],
            "companies": companies,
            "years": valid_years,
            "metric": metric_result["metric"],
            "metric_confidence":
                metric_result["confidence"],
        }
