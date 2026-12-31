import re
from nebius_client import NebiusClient


class FactExtractor:

    def __init__(self):
        self.client = NebiusClient()

    def is_negated(self, message, first, second):

        start = message.lower().find(first.lower())
        end = message.lower().find(second.lower())

        if start == -1 or end == -1:
            return False

        if start > end:
            start, end = end, start

        context = message[start:end + len(second)].lower()

        return bool(re.search(
            r"\b(?:not|never|no|n't)\b",
            context
        ))

    def create_mock_response(self, message, source_id):

        entities = []
        facts = []
        entity_map = {}
        project_aliases = {}

        def add_entity(entity_type, label):

            key = label.lower()

            if key in entity_map:
                return entity_map[key]

            mention_id = f"E{len(entities) + 1}"

            entities.append({
                "mention_id": mention_id,
                "type": entity_type,
                "label": label,
                "confidence": 0.95
            })

            entity_map[key] = mention_id
            return mention_id

        # Extract project names in both formats
        project_patterns = [
            r"\bProject\s+([A-Z][A-Za-z0-9_-]*)\b",
            r"\b([A-Z][A-Za-z0-9_-]*)\s+Project\b"
        ]

        ignored_words = {
            "will", "is", "was", "has", "had",
            "does", "can", "could", "should",
            "would", "may", "might", "must"
        }

        for pattern in project_patterns:

            for match in re.finditer(pattern, message, re.IGNORECASE):

                name = (
                    match.group(1).capitalize()
                )

                if name.lower() in ignored_words:
                    continue

                canonical_name = f"Project {name}"

                if canonical_name.lower() not in entity_map:

                    entity_id = add_entity(
                        "project", canonical_name
                    )

                    project_aliases[canonical_name] = match.group(0)

        # Masked project labels from the frontend, e.g. [PROJECT_1]
        for label in re.findall(r"\[PROJECT_\d+\]", message):
            add_entity("project", label)
            project_aliases[label] = label

        projects = list(project_aliases.keys())

        # Extract suppliers
        suppliers = re.findall(
            r"\bSupplier\s+[A-Z][A-Za-z0-9_-]*",
            message,
            re.IGNORECASE
        )

        suppliers += re.findall(r"\[SUPPLIER_\d+\]", message)
        suppliers = list(dict.fromkeys(suppliers))

        # Extract months
        months = re.findall(
            r"\b(January|February|March|April|May|June|July|"
            r"August|September|October|November|December)\b",
            message,
            re.IGNORECASE
        )

        months = list(dict.fromkeys(
            month.capitalize() for month in months
        ))

        for supplier in suppliers:
            add_entity("supplier", supplier)

        for month in months:
            add_entity("month", month)

        # Extract project-supplier relationships
        for project in projects:

            alias = project_aliases[project]

            for supplier in suppliers:

                pattern = (
                    re.escape(alias) +
                    r".{0,60}\b(?:works with|working with|"
                    r"partners with|associated with)\b.{0,60}" +
                    re.escape(supplier)
                )

                reverse_pattern = (
                    re.escape(supplier) +
                    r".{0,60}\b(?:works with|working with|"
                    r"partners with|associated with)\b.{0,60}" +
                    re.escape(alias)
                )

                if (
                    re.search(pattern, message, re.IGNORECASE)
                    or re.search(reverse_pattern, message, re.IGNORECASE)
                ):

                    if self.is_negated(message, alias, supplier):
                        continue

                    facts.append({
                        "fact_id": f"F{len(facts) + 1}",
                        "source_id": source_id,
                        "subject": entity_map[project.lower()],
                        "predicate": "associated_with",
                        "object": entity_map[supplier.lower()],
                        "confidence": 0.95,
                        "suggested_sensitivity": "confidential"
                    })

        # Extract project launch relationships
        for project in projects:

            alias = project_aliases[project]

            for month in months:

                pattern = (
                    re.escape(alias) +
                    r".{0,60}\b(?:launches|launching|"
                    r"will launch|is launching)\b.{0,60}" +
                    re.escape(month)
                )

                if re.search(pattern, message, re.IGNORECASE):

                    if self.is_negated(message, alias, month):
                        continue

                    facts.append({
                        "fact_id": f"F{len(facts) + 1}",
                        "source_id": source_id,
                        "subject": entity_map[project.lower()],
                        "predicate": "launches_in",
                        "object": entity_map[month.lower()],
                        "confidence": 0.95,
                        "suggested_sensitivity": "confidential"
                    })

        return {
            "schema_version": "1.0",
            "entities": entities,
            "facts": facts
        }

    def extract_facts(self, message, source_id):

        system_prompt = """
        You are an information extraction engine.

        Extract entities and relationships from employee messages.

        Return JSON with schema_version, entities and facts.

        Facts must include fact_id, source_id, subject,
        predicate, object, confidence and suggested_sensitivity.

        Entity references must use mention IDs.
        Respect negation.
        Do not invent relationships.
        Return JSON only.
        """

        user_prompt = f"""
        Source ID: {source_id}

        Employee message:
        {message}
        """

        mock_response = self.create_mock_response(
            message, source_id
        )

        return self.client.generate_json(
            system_prompt,
            user_prompt,
            mock_response
        )