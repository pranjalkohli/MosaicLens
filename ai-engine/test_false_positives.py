from fact_extraction import FactExtractor
from outsider_simulation import OutsiderSimulator

extractor = FactExtractor()
simulator = OutsiderSimulator()

# Test 1: Entities mentioned without a relationship
message_1 = "Project Falcon and March were discussed in today's meeting."

result_1 = extractor.extract_facts(
    message_1,
    "DISCLOSURE_001"
)

print("\nTEST 1: Unrelated entities")
print("Extracted entities:", result_1["entities"])
print("Extracted facts:", result_1["facts"])


# Test 2: Project and supplier mentioned without association
message_2 = "Project Nova and Supplier Y were discussed separately."

result_2 = extractor.extract_facts(
    message_2,
    "DISCLOSURE_002"
)

print("\nTEST 2: No supplier relationship")
print("Extracted entities:", result_2["entities"])
print("Extracted facts:", result_2["facts"])


# Test 3: Explicit relationship
message_3 = "Project Falcon works with Supplier X."

result_3 = extractor.extract_facts(
    message_3,
    "DISCLOSURE_003"
)

print("\nTEST 3: Explicit relationship")
print("Extracted facts:", result_3["facts"])


# Add all disclosures to outsider simulation
simulator.add_disclosure(result_1)
simulator.add_disclosure(result_2)
simulator.add_disclosure(result_3)

print("\nFINAL INFERENCE:")
print(simulator.simulate())