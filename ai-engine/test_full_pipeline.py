from fact_extraction import FactExtractor
from outsider_simulation import OutsiderSimulator
from inference_scoring import InferenceScorer

extractor = FactExtractor()
simulator = OutsiderSimulator()
scorer = InferenceScorer()

# Employee message 1
message_1 = "Project Falcon works with Supplier X."

print("\nProcessing Disclosure 1...")

extraction_1 = extractor.extract_facts(
    message_1,
    "DISCLOSURE_001"
)

simulator.add_disclosure(extraction_1)

print("Extracted facts:", extraction_1["facts"])


# Employee message 2
message_2 = "Project Falcon will launch in March."

print("\nProcessing Disclosure 2...")

extraction_2 = extractor.extract_facts(
    message_2,
    "DISCLOSURE_002"
)

simulator.add_disclosure(extraction_2)

print("Extracted facts:", extraction_2["facts"])


# Generate cumulative inference
result = simulator.simulate()

# Calculate confidence
result["inferences"] = scorer.score_inferences(
    result["inferences"],
    simulator.knowledge_base
)

print("\n" + "=" * 50)
print("FINAL MOSAIC LENS INFERENCE")
print("=" * 50)

print(result)

print("\nTotal disclosures:", 2)
print("Total facts collected:", len(simulator.knowledge_base))