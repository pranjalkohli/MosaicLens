import re


class EntityResolver:

    def __init__(self):

        self.entities = {}
        self.entity_lookup = {}
        self.aliases = {}

    def normalize(self, label):

        label = label.lower().strip()

        label = re.sub(r"[^a-z0-9\s]", "", label)

        words = sorted(label.split())

        return " ".join(words)

    def resolve(self, label, entity_type="unknown"):

        normalized_name = self.normalize(label)

        lookup_key = (
            entity_type.lower(),
            normalized_name
        )

        if lookup_key in self.entity_lookup:

            canonical_id = self.entity_lookup[lookup_key]

            if label not in self.entities[canonical_id]["aliases"]:

                self.entities[canonical_id]["aliases"].append(label)

            return canonical_id

        canonical_id = f"ENTITY_{len(self.entities) + 1}"

        self.entity_lookup[lookup_key] = canonical_id

        self.entities[canonical_id] = {

            "canonical_name": label,

            "entity_type": entity_type,

            "aliases": [label]

        }

        self.aliases[canonical_id] = (
            self.entities[canonical_id]["aliases"]
        )

        return canonical_id

    def get_entities(self):

        return self.entities

    def get_aliases(self, canonical_id):

        return self.aliases.get(canonical_id, [])