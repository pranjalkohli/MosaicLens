class OutsiderSimulator:

    def __init__(self):
        self.knowledge_base = []
        self.entities = {}
        self.entity_lookup = {}
        self.entity_aliases = {}
        self.seen_fact_ids = set()

    def add_disclosure(self, extraction_result):

        facts = extraction_result.get("facts", [])
        entities = extraction_result.get("entities", [])

        source_id = (
            facts[0].get("source_id", "UNKNOWN")
            if facts else "UNKNOWN"
        )

        # Match entities across different disclosures
        for entity in entities:

            mention_id = entity["mention_id"]
            label = entity["label"]

            normalized_label = label.strip().lower()

            if normalized_label not in self.entity_lookup:

                canonical_id = f"ENTITY_{len(self.entities) + 1}"

                self.entity_lookup[normalized_label] = canonical_id
                self.entities[canonical_id] = label

            else:
                canonical_id = self.entity_lookup[normalized_label]

            alias = f"{source_id}:{mention_id}"
            self.entity_aliases[alias] = canonical_id

        # Add facts using canonical entity IDs
        for fact in facts:

            original_fact_id = fact["fact_id"]
            unique_fact_id = f"{source_id}:{original_fact_id}"

            if unique_fact_id in self.seen_fact_ids:
                continue

            subject_alias = f"{source_id}:{fact['subject']}"
            object_alias = f"{source_id}:{fact['object']}"

            updated_fact = fact.copy()

            updated_fact["fact_id"] = unique_fact_id
            updated_fact["subject"] = self.entity_aliases.get(
                subject_alias, subject_alias
            )
            updated_fact["object"] = self.entity_aliases.get(
                object_alias, object_alias
            )

            self.knowledge_base.append(updated_fact)
            self.seen_fact_ids.add(unique_fact_id)

        return self.knowledge_base

    def simulate(self):

        connections = {}

        for fact in self.knowledge_base:

            subject = fact["subject"]
            connections.setdefault(subject, []).append(fact)

        inferences = []
        inference_id = 1

        for entity_id, facts in connections.items():

            if len(facts) < 2:
                continue

            entity_name = self.entities.get(entity_id, entity_id)

            relationships = []

            for fact in facts:

                object_name = self.entities.get(
                    fact["object"], fact["object"]
                )

                predicate = fact["predicate"]

                if predicate == "associated_with":
                    relationships.append(
                        f"is associated with {object_name}"
                    )

                elif predicate == "launches_in":
                    relationships.append(
                        f"is scheduled to launch in {object_name}"
                    )

                else:
                    relationships.append(
                        f"has relationship {predicate} with {object_name}"
                    )

            description = (
                f"{entity_name} " + " and ".join(relationships) + "."
            )

            supporting_fact_ids = [
                fact["fact_id"] for fact in facts
            ]

            confidence = round(
                sum(fact["confidence"] for fact in facts) / len(facts),
                2
            )

            inferences.append({
                "inference_id": f"I{inference_id}",
                "inferred_information": description,
                "supporting_fact_ids": supporting_fact_ids,
                "confidence": confidence
            })

            inference_id += 1

        return {
            "schema_version": "1.0",
            "inferences": inferences
        }