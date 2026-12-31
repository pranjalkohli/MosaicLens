
from graph_manager import KnowledgeGraph
from tavily_checker import assess_public_availability


kg = KnowledgeGraph()

# Create entities
kg.add_entity("project_falcon", "project", "Project Falcon")
kg.add_entity("supplier_x", "supplier", "Supplier X")
kg.add_entity("march", "month", "March")

# Fact 1
kg.add_relationship(
    "project_falcon",
    "supplier_x",
    "associated_with",
    sensitivity="internal"
)

# Fact 2
kg.add_relationship(
    "project_falcon",
    "march",
    "launches_in",
     sensitivity="confidential"
)

# Disclosures of fact 1
kg.add_disclosure(
    "project_falcon",
    "supplier_x",
    "associated_with",
    "disclosure_001",
    "session_001"
)

kg.add_disclosure(
    "project_falcon",
    "supplier_x",
    "associated_with",
    "disclosure_002",
    "session_002"
)

# Disclosure of fact 2
kg.add_disclosure(
    "project_falcon",
    "march",
    "launches_in",
    "disclosure_003",
    "session_003"
)

kg.display_graph()

print("\n--- EXPOSURE ANALYSIS ---")

result = kg.analyze_entity_exposure("project_falcon")

for key, value in result.items():
    print(f"{key}: {value}")


print("\n--- RISK ASSESSMENT ---")

risk = kg.assess_entity_risk("project_falcon")

print("Project:", risk["entity"])
print("Risk Score:", risk["risk_score"])
print("Risk Level:", risk["risk_level"])

print("\nIndividual Fact Risks:")

for fact in risk["facts"]:
    print(fact)


print("\n--- FACT COMBINATIONS ---")

combinations = kg.detect_fact_combinations("project_falcon")

for index, combination in enumerate(combinations, start=1):

    print(f"\nCombination {index}")

    print("Fact 1:", combination["fact_1"])
    print("Fact 2:", combination["fact_2"])


print("\n--- DYNAMIC JSON INGESTION ---")

ai_output = {
    "schema_version": "1.0",
    "entities": [
        {
            "mention_id": "E1",
            "type": "project",
            "label": "Project Orion"
        },
        {
            "mention_id": "E2",
            "type": "supplier",
            "label": "Supplier Y"
        },
        {
            "mention_id": "E3",
            "type": "month",
            "label": "September"
        }
    ],
    "facts": [
        {
            "fact_id": "F1",
            "source_id": "DISCLOSURE_004",
            "subject": "E1",
            "predicate": "associated_with",
            "object": "E2",
            "suggested_sensitivity": "confidential"
        },
        {
            "fact_id": "F2",
            "source_id": "DISCLOSURE_004",
            "subject": "E1",
            "predicate": "launches_in",
            "object": "E3",
            "suggested_sensitivity": "confidential"
        }
    ]
}

result = kg.ingest_extracted_data(
    ai_output,
    session_ref="session_004"
)

print(result)

kg.display_graph()

print("\n--- REVERSE INFERENCE VALIDATION ---")

inference_output = {
    "schema_version": "1.0",
    "inferences": [
        {
            "inference_id": "I1",
            "inferred_information": "A product launch may be planned for September",
            "supporting_fact_ids": ["F1", "F2"],
            "source_ids": ["DISCLOSURE_004"],
            "confidence": 0.87
        }
    ]
}

validation = kg.validate_reverse_inferences(inference_output)

print(validation)

print("\n--- INFERENCE RISK ASSESSMENT ---")

for inference in inference_output["inferences"]:

    inference_risk = kg.assess_inference_risk(inference)

    print(inference_risk)


print("\n--- RISK WITH PUBLIC CONTEXT ---")

inference = inference_output["inferences"][0]

public_assessment = assess_public_availability(
    inference["inferred_information"]
)

final_risk = kg.assess_inference_with_public_context(
    inference,
    public_assessment
)

def create_security_decision(self, risk_assessment):

        if not isinstance(risk_assessment, dict):
            raise ValueError("Risk assessment must be a dictionary")

        risk_level = risk_assessment.get("risk_level")
        risk_score = risk_assessment.get("risk_score")

        if risk_level not in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}:
            raise ValueError("Invalid risk level")

        if not isinstance(risk_score, (int, float)):
            raise ValueError("Invalid risk score")

        if risk_level == "CRITICAL":
            action = "BLOCK"
            message = "Critical security risk detected. This information may expose sensitive data."

        elif risk_level == "HIGH":
            action = "BLOCK"
            message = "High security risk detected. The combined information could reveal sensitive details."

        elif risk_level == "MEDIUM":
            action = "WARN"
            message = "Potential information exposure detected. Review this prompt before proceeding."

        else:
            action = "ALLOW"
            message = "No significant information exposure detected."

        return {
            "action": action,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "message": message,
            "supporting_facts": risk_assessment.get(
                "supporting_facts", []
            ),
            "public_information_found": risk_assessment.get(
                "public_information_found", False
            )
        }

print("Public information found:", final_risk["public_information_found"])
print("Original risk:", final_risk["risk_score"])
print("Final risk level:", final_risk["risk_level"])

print("\n--- GRAPH VISUALIZATION DATA ---")

visualization_data = kg.export_visualization_data()

print(visualization_data)




print("\n--- SECURITY DECISION ---")

decision = kg.create_security_decision({
    "risk_level": "HIGH",
    "risk_score": 52,
    "supporting_facts": [
        {"fact_id": "F1", "sensitivity": "confidential"},
        {"fact_id": "F2", "sensitivity": "confidential"}
    ],
    "public_information_found": False
})

print(decision)