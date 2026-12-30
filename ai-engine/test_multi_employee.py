from fact_extraction import FactExtractor
from outsider_simulation import OutsiderSimulator
from inference_scoring import InferenceScorer
from evaluator import InferenceEvaluator

extractor = FactExtractor()
simulator = OutsiderSimulator()
scorer = InferenceScorer()
evaluator = InferenceEvaluator()

# Hidden company secrets
secrets = {
    "Secret 1": ["Project Falcon", "Supplier X", "March"],
    "Secret 2": ["Project Nova", "Supplier Y", "June"]
}

# Four employees sharing separate pieces of information
employees = [
    {
        "employee": "Employee 1",
        "source_id": "DISCLOSURE_001",
        "message": "Project Falcon works with Supplier X."
    },
    {
        "employee": "Employee 2",
        "source_id": "DISCLOSURE_002",
        "message": "Project Nova works with Supplier Y."
    },
    {
        "employee": "Employee 3",
        "source_id": "DISCLOSURE_003",
        "message": "Project Falcon will launch in March."
    },
    {
        "employee": "Employee 4",
        "source_id": "DISCLOSURE_004",
        "message": "Project Nova will launch in June."
    }
]

detected_secrets = set()

for employee in employees:

    print("\n" + "=" * 55)
    print("PROCESSING:", employee["employee"])
    print("MESSAGE:", employee["message"])

    extracted = extractor.extract_facts(
        employee["message"],
        employee["source_id"]
    )

    simulator.add_disclosure(extracted)

    result = simulator.simulate()

    result["inferences"] = scorer.score_inferences(
        result["inferences"],
        simulator.knowledge_base
    )

    print("\nCURRENT INFERENCES:")

    for inference in result["inferences"]:
        print(inference)

    # Check which hidden secrets have become inferable
    for secret_name, keywords in secrets.items():

        evaluation = evaluator.evaluate(
            result["inferences"],
            keywords
        )

        if (
            evaluation["correct_inferences"] > 0
            and secret_name not in detected_secrets
        ):

            detected_secrets.add(secret_name)

            print("\n*** SECRET RECONSTRUCTED ***")
            print("Secret:", secret_name)
            print("Tipping-point disclosure:", employee["source_id"])


print("\n" + "=" * 55)
print("FINAL SIMULATION SUMMARY")
print("=" * 55)

print("Employees processed:", len(employees))
print("Total disclosures:", len(employees))
print("Total facts collected:", len(simulator.knowledge_base))
print("Secrets reconstructed:", len(detected_secrets))
print("Secrets remaining hidden:", len(secrets) - len(detected_secrets))