from fact_extraction import FactExtractor
from outsider_simulation import OutsiderSimulator
from inference_scoring import InferenceScorer
from evaluator import InferenceEvaluator

extractor = FactExtractor()
simulator = OutsiderSimulator()
scorer = InferenceScorer()
evaluator = InferenceEvaluator()

# Hidden company information
ground_truth = [
    "Project Falcon",
    "Supplier X",
    "March"
]

# Employee disclosures
disclosures = [
    {
        "source_id": "DISCLOSURE_001",
        "message": "Project Falcon works with Supplier X."
    },
    {
        "source_id": "DISCLOSURE_002",
        "message": "Project Falcon will launch in March."
    }
]

tipping_point = None

for disclosure in disclosures:

    print("\nProcessing:", disclosure["source_id"])

    # Extract facts from employee message
    extracted_data = extractor.extract_facts(
        disclosure["message"],
        disclosure["source_id"]
    )

    # Add facts to outsider's knowledge
    knowledge_base = simulator.add_disclosure(
        extracted_data
    )

    # Generate cumulative inferences
    result = simulator.simulate()

    # Calculate confidence
    result["inferences"] = scorer.score_inferences(
        result["inferences"],
        knowledge_base
    )

    # Evaluate against hidden information
    evaluation = evaluator.evaluate(
        result["inferences"],
        ground_truth
    )

    print("Inferences:", result["inferences"])
    print("Evaluation:", evaluation)

    # Identify first disclosure that reveals the secret
    if (
        tipping_point is None
        and evaluation["correct_inferences"] > 0
    ):
        tipping_point = disclosure["source_id"]


print("\n" + "=" * 50)
print("TIPPING POINT ANALYSIS")
print("=" * 50)

if tipping_point:
    print("Tipping point detected!")
    print("Critical disclosure:", tipping_point)
else:
    print("No tipping point detected.")