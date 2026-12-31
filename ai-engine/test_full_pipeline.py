from fact_extraction import FactExtractor
from outsider_simulation import OutsiderSimulator
from inference_scoring import InferenceScorer
from contradiction_detection import ContradictionDetector

extractor = FactExtractor()
simulator = OutsiderSimulator()
scorer = InferenceScorer()
detector = ContradictionDetector()

messages = [
    ("Project Falcon works with Supplier X.", "DISCLOSURE_001"),
    ("Project Falcon will launch in March.", "DISCLOSURE_002"),
    ("Supplier X is handling hardware.", "DISCLOSURE_003")
]

for message, source_id in messages:

    print(f"\nProcessing {source_id}...")

    extraction = extractor.extract_facts(message, source_id)

    simulator.add_disclosure(extraction)

    print("Extracted facts:", extraction["facts"])

knowledge_base = simulator.get_knowledge_base()

inference_result = simulator.simulate()

contradictions = detector.detect(knowledge_base)

scored_inferences = []

for inference in inference_result["inferences"]:

    score = scorer.calculate_inference_score(
        inference,
        knowledge_base,
        contradictions
    )

    scored_inferences.append(score)

print("\n" + "=" * 50)
print("FINAL MOSAIC LENS INFERENCE")
print("=" * 50)

for inference in scored_inferences:
    print(inference)

print("\nTotal disclosures:", len(messages))
print("Total facts collected:", len(knowledge_base["facts"]))
print("Total inferences:", len(scored_inferences))
print("Total contradictions:", contradictions["contradiction_count"])