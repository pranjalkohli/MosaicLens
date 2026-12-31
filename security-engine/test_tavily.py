
from tavily_checker import assess_public_availability

test_inference = "Public information about renewable energy projects in India"

result = assess_public_availability(test_inference)

print("\n--- PUBLIC AVAILABILITY ASSESSMENT ---")
print("Already Public:", result["is_public"])
print("Evidence Count:", result["public_evidence_count"])

for evidence in result["evidence"]:
    print("\nTitle:", evidence["title"])
    print("URL:", evidence["url"])
    print("Relevance:", evidence["relevance"])
