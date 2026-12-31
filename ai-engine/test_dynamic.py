from fact_extraction import FactExtractor

extractor = FactExtractor()

# Test 1
message_1 = "Project Falcon works with Supplier X."

result_1 = extractor.extract_facts(
    message_1,
    "DISCLOSURE_001"
)

print("\nTEST 1: Supplier Relationship")
print(result_1)


# Test 2
message_2 = "Project Falcon will launch in March."

result_2 = extractor.extract_facts(
    message_2,
    "DISCLOSURE_002"
)

print("\nTEST 2: Launch Information")
print(result_2)


# Test 3
message_3 = "Project Nova works with Supplier Y and launches in June."

result_3 = extractor.extract_facts(
    message_3,
    "DISCLOSURE_003"
)

print("\nTEST 3: Different Project")
print(result_3)