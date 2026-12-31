from entity_resolution import EntityResolver


class OutsiderSimulator:

    def __init__(self):

        self.knowledge_base = []
        self.entities = {}
        self.entity_aliases = {}
        self.seen_fact_ids = set()

        self.resolver = EntityResolver()

    # --------------------------------
    # ADD DISCLOSURE
    # --------------------------------

    def add_disclosure(self, extraction_result):

        facts = extraction_result.get("facts", [])
        entities = extraction_result.get("entities", [])

        source_id = (
            facts[0].get("source_id", "UNKNOWN")
            if facts else "UNKNOWN"
        )

        # Resolve entities
        for entity in entities:

            mention_id = entity["mention_id"]
            label = entity["label"]
            entity_type = entity.get("type", "unknown")

            canonical_id = self.resolver.resolve(
                label,
                entity_type
            )

            self.entities[canonical_id] = (
                self.resolver.entities[canonical_id]["canonical_name"]
            )

            alias = f"{source_id}:{mention_id}"
            self.entity_aliases[alias] = canonical_id

        # Add facts to knowledge base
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

    # --------------------------------
    # BUILD CONNECTIONS
    # --------------------------------

    def get_connections(self):

        connections = {}

        for fact in self.knowledge_base:

            subject = fact["subject"]
            obj = fact["object"]

            connections.setdefault(
                subject, []
            ).append((fact, "subject"))

            connections.setdefault(
                obj, []
            ).append((fact, "object"))

        return connections

    # --------------------------------
    # MULTI-HOP OUTSIDER SIMULATION
    # --------------------------------

    def simulate(self):

        connections = self.get_connections()

        inferences = []
        seen_paths = set()

        MAX_DEPTH = 3

        for start_entity in connections:

            stack = [
                (start_entity, [], {start_entity})
            ]

            while stack:

                current_entity, path, visited = stack.pop()

                # Generate inference after at least 2 connected facts
                if len(path) >= 2:

                    fact_ids = tuple(
                        sorted(
                            fact["fact_id"]
                            for fact, role in path
                        )
                    )

                    if fact_ids not in seen_paths:

                        seen_paths.add(fact_ids)

                        relationships = []
                        confidences = []

                        for fact, role in path:

                            subject = self.entities.get(
                                fact["subject"],
                                fact["subject"]
                            )

                            obj = self.entities.get(
                                fact["object"],
                                fact["object"]
                            )

                            relationships.append(
                                f"{subject} {fact['predicate']} {obj}"
                            )

                            confidences.append(
                                fact.get("confidence", 0.5)
                            )

                        inferences.append({

                            "inference_id": (
                                f"I{len(inferences) + 1}"
                            ),

                            "inferred_information": (
                                "An outsider can connect these disclosures: "
                                + "; ".join(relationships)
                                + "."
                            ),

                            "supporting_fact_ids": [
                                fact["fact_id"]
                                for fact, role in path
                            ],

                            "confidence": round(
                                sum(confidences) / len(confidences),
                                2
                            )
                        })

                # Stop exploring after maximum depth
                if len(path) >= MAX_DEPTH:
                    continue

                # Explore neighbouring entities
                for fact, role in connections[current_entity]:

                    if role == "subject":
                        next_entity = fact["object"]
                    else:
                        next_entity = fact["subject"]

                    if next_entity in visited:
                        continue

                    stack.append((
                        next_entity,
                        path + [(fact, role)],
                        visited | {next_entity}
                    ))

        return {
            "schema_version": "1.0",
            "inferences": inferences
        }

    # --------------------------------
    # GET KNOWLEDGE BASE
    # --------------------------------

    def get_knowledge_base(self):

        return {
            "entities": self.entities,
            "facts": self.knowledge_base
        }