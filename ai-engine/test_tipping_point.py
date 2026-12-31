from fact_extraction import FactExtractor
from secret_reconstruction import SecretReconstructor

extractor = FactExtractor()
reconstructor = SecretReconstructor()

disclosures = [
    {
        "source_id": "DISCLOSURE_001",
        "message": "Project Orion is associated with Supplier Y."
    },
    {
        "source_id": "DISCLOSURE_002",
        "message": "Project Orion will launch in September."
    },
    {
        "source_id": "DISCLOSURE_003",
        "message": "Supplier Y is handling hardware."
    }
]

extracted_disclosures = []

for disclosure in disclosures:
    print("\nProcessing:", disclosure["source_id"])

    extracted = extractor.extract_facts(
        disclosure["message"],
        disclosure["source_id"]
    )

    extracted_disclosures.append(extracted)
    print("Extracted facts:", extracted["facts"])

result = reconstructor.detect_critical_disclosure(
    extracted_disclosures
)

print("\n" + "=" * 50)
print("TIPPING POINT ANALYSIS")
print("=" * 50)

for item in result["critical_disclosures"]:
    print("\nSecret:", item["secret_id"])
    print("Critical disclosure:", item["critical_disclosure_id"])
    print("Confidence:", item["confidence"])
    print("Supporting facts:", item["supporting_fact_ids"])

if result["critical_disclosures"]:
    print("\nTipping point successfully detected!")
else:
    print("\nNo tipping point detected.")

print("\nDisclosure history:")
for item in result["disclosure_history"]:
    print(item["disclosure_id"], "->", [
        r["is_reconstructed"]
        for r in item["reconstruction_results"]
    ])