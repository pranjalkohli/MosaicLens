from fact_extraction import FactExtractor

extractor = FactExtractor()

messages = [
    "Project Falcon works with Supplier X.",
    "Project Falcon is NOT associated with Supplier X.",
    "Project Nova never works with Supplier Y.",
    "Project Orion will launch in March.",
    "Project Titan is not launching in June."
]

for index, message in enumerate(messages, start=1):

    result = extractor.create_mock_response(
        message,
        f"DISCLOSURE_{index:03d}"
    )

    print(f"\nMessage: {message}")
    print("Extracted facts:", result["facts"])