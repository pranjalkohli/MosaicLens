
from graph_manager import KnowledgeGraph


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

