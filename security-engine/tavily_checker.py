
import os
import requests
from dotenv import load_dotenv

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
TAVILY_SEARCH_URL = "https://api.tavily.com/search"


def search_public_information(query):


    if not TAVILY_API_KEY:
        raise ValueError("TAVILY_API_KEY not found in environment")

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty")

    headers = {
        "Authorization": f"Bearer {TAVILY_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "query": query,
        "search_depth": "basic",
        "max_results": 5
    }

    response = requests.post(
        TAVILY_SEARCH_URL,
        headers=headers,
        json=payload,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    return {
        "query": data.get("query"),
        "results": [
            {
                "title": result.get("title"),
                "url": result.get("url"),
                "content": result.get("content"),
                "score": result.get("score")
            }
            for result in data.get("results", [])
        ]
    }

def assess_public_availability(inferred_information):

    search_result = search_public_information(inferred_information)

    results = search_result["results"]

    public_evidence = []

    for result in results:

        if result.get("score", 0) >= 0.75:

            public_evidence.append({
                "title": result["title"],
                "url": result["url"],
                "relevance": result["score"]
            })

    return {
        "is_public": len(public_evidence) > 0,
        "public_evidence_count": len(public_evidence),
        "evidence": public_evidence
    }
