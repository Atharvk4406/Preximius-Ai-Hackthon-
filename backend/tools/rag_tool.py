import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Any

# Curated Knowledge Base Documents for RAG Indexing
KNOWLEDGE_BASE = [
    {
        "id": "doc_hackathon_brief",
        "title": "Pleximus AI Hackathon Brief (FAMT Ratnagiri)",
        "content": "Pleximus Inc. AI Hackathon Brief - Day 1 at FAMT Ratnagiri, Department of AI & ML. Participants build an AI agent that takes real actions using tools (math, weather, currency, text utils). Core tools include Calculator, Weather Lookup (Open-Meteo), and Word/Text Utility. Extension tools include GitHub Repo Info, Unit Converter, Currency Converter, Wikipedia Summary, Timezone, To-Do List, Prime Checker, and Jokes. Evaluation criteria: correct tool selection, edge case handling, readable code, and 2-minute project demo video."
    },
    {
        "id": "doc_api_references",
        "title": "API Reference Documentation",
        "content": "Weather Lookup uses Open-Meteo Geocoding (geocoding-api.open-meteo.com) and Forecast API (api.open-meteo.com). GitHub Info uses api.github.com/repos/owner/repo. Currency Converter uses open.er-api.com/v6/latest/USD. Wikipedia Summary uses en.wikipedia.org/api/rest_v1/page/summary. Joke fetcher uses official-joke-api.appspot.com/random_joke. All endpoints support standard HTTP GET requests."
    },
    {
        "id": "doc_ml_ensemble",
        "title": "Machine Learning Ensemble Learning Architecture",
        "content": "Ensemble learning combines predictions from multiple machine learning models to improve classification accuracy and robustness. Common algorithms include Random Forest Classifier (bagging decision trees), Naive Bayes (probabilistic classifier based on Bayes theorem), and Logistic Regression / Support Vector Classifier. Voting Classifiers combine soft or hard probabilities across ensemble estimators to reduce variance and overfitting."
    },
    {
        "id": "doc_react_agent",
        "title": "ReAct Agent Framework & Tool Calling",
        "content": "ReAct (Reasoning and Acting) framework combines Large Language Models with external tool execution. The agent receives a prompt, performs step-by-step reasoning, selects a specific tool function, formats arguments, executes Python code, inspects execution output, and synthesizes a final natural language answer for the user."
    },
    {
        "id": "doc_logic_engine",
        "title": "Symbolic Logic & Expert Inference Engine",
        "content": "Symbolic Logic engines execute deterministic rule-based reasoning using predicate logic, truth tables, and forward-chaining. Rules consist of antecedents (IF conditions) and consequents (THEN conclusions). Combining LLMs with symbolic logic engines prevents hallucinations and ensures 100% compliance with business rules and constraints."
    }
]


class LocalRAGStore:
    def __init__(self, documents: List[Dict[str, str]]):
        self.docs = documents
        self.corpus = [d["content"] for d in documents]
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.doc_vectors = self.vectorizer.fit_transform(self.corpus)

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        if not query or not query.strip():
            return []

        query_vec = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, self.doc_vectors).flatten()
        
        # Get top-k indices sorted by similarity score
        top_indices = np.argsort(similarities)[::-1][:top_k]

        results = []
        for idx in top_indices:
            score = round(float(similarities[idx]), 4)
            if score > 0.01:  # Relevance threshold
                doc = self.docs[idx]
                results.append({
                    "id": doc["id"],
                    "title": doc["title"],
                    "similarity_score": score,
                    "relevance": f"{round(score * 100, 1)}%",
                    "snippet": doc["content"]
                })

        return results


# Global RAG Instance
_RAG_ENGINE = LocalRAGStore(KNOWLEDGE_BASE)


def rag_query(query: str, top_k: int = 3) -> Dict[str, Any]:
    """
    RAG (Retrieval-Augmented Generation) Tool.
    Searches the embedded vector knowledge base using TF-IDF vectorization and Cosine Similarity.
    Returns relevant document passages with similarity confidence scores.
    """
    if not query or not isinstance(query, str):
        return {"error": "RAG query must be a non-empty string."}

    results = _RAG_ENGINE.search(query.strip(), top_k=top_k)

    if not results:
        return {
            "query": query,
            "results_found": 0,
            "summary": f"No highly relevant documents found in RAG knowledge base for query: '{query}'."
        }

    top_doc = results[0]
    return {
        "query": query,
        "results_found": len(results),
        "top_match": top_doc["title"],
        "similarity_score": top_doc["similarity_score"],
        "retrieved_documents": results,
        "formatted": f"📚 RAG Context Found [{top_doc['title']} - Match: {top_doc['relevance']}]:\n\n\"{top_doc['snippet']}\""
    }
