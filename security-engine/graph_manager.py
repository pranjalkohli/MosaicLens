
import networkx as nx
from datetime import datetime, timezone


class KnowledgeGraph:


    def assess_entity_risk(self, entity_id):

        if entity_id not in self.graph:
            raise ValueError("Entity does not exist")

        sensitivity_weights = {
            "public": 0,
            "internal": 10,
            "confidential": 25,
            "restricted": 40
        }

        total_risk = 0
        fact_details = []

        connected_edges = list(
            self.graph.in_edges(entity_id, data=True)
        ) + list(
            self.graph.out_edges(entity_id, data=True)
        )

        for source, target, attributes in connected_edges:

            sensitivity = attributes["sensitivity"]
            base_risk = sensitivity_weights[sensitivity]

            unique_sessions = len({
                disclosure["session_ref"]
                for disclosure in attributes["disclosures"]
            })

            additional_risk = min(
                max(unique_sessions - 1, 0) * 5,
                15
            )

            fact_risk = base_risk + additional_risk

            total_risk += fact_risk

            fact_details.append({
                "fact": attributes["relationship"],
                "sensitivity": sensitivity,
                "unique_sessions": unique_sessions,
                "risk_score": fact_risk
            })

        total_risk = min(total_risk, 100)

        if total_risk >= 70:
            risk_level = "CRITICAL"
        elif total_risk >= 45:
            risk_level = "HIGH"
        elif total_risk >= 20:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        return {
            "entity": entity_id,
            "risk_score": total_risk,
            "risk_level": risk_level,
            "facts": fact_details
        }


    def __init__(self):
        self.graph = nx.MultiDiGraph()

    def add_entity(self, entity_id, entity_type, label=None):

        if entity_id in self.graph:
            return False

        self.graph.add_node(
            entity_id,
            entity_type=entity_type,
            label=label or entity_id
        )

        return True

    
    
    def add_relationship(
        self,
        source,
        target,
        relationship,
        sensitivity="internal"
    ):

        allowed_levels = {
            "public",
            "internal",
            "confidential",
            "restricted"
        }

        if sensitivity not in allowed_levels:
            raise ValueError("Invalid sensitivity level")

        if source not in self.graph:
            raise ValueError(f"Source entity '{source}' does not exist")

        if target not in self.graph:
            raise ValueError(f"Target entity '{target}' does not exist")

        if self.graph.has_edge(source, target):

            for key, attributes in self.graph[source][target].items():

                if attributes["relationship"] == relationship:
                    return key

        return self.graph.add_edge(
            source,
            target,
            relationship=relationship,
            sensitivity=sensitivity,
            disclosures=[]
        )



    def add_disclosure(
        self,
        source,
        target,
        relationship,
        disclosure_ref,
        session_ref
    ):

        if source not in self.graph or target not in self.graph:
            raise ValueError("Entity does not exist")

        matching_edge = None

        for key, attributes in self.graph[source][target].items():
            if attributes["relationship"] == relationship:
                matching_edge = key
                break

        if matching_edge is None:
            raise ValueError("Relationship does not exist")

        disclosures = self.graph[source][target][matching_edge]["disclosures"]

        for disclosure in disclosures:
            if disclosure["disclosure_ref"] == disclosure_ref:
                return False

        disclosures.append({
            "disclosure_ref": disclosure_ref,
            "session_ref": session_ref,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })

        return True

    
    def analyze_entity_exposure(self, entity_id):

        if entity_id not in self.graph:
            raise ValueError("Entity does not exist")

        related_facts = []

        for source, target, key, attributes in self.graph.in_edges(
            entity_id, keys=True, data=True
        ):
            related_facts.append(attributes)

        for source, target, key, attributes in self.graph.out_edges(
            entity_id, keys=True, data=True
        ):
            related_facts.append(attributes)

        all_disclosures = []

        for fact in related_facts:
            all_disclosures.extend(fact["disclosures"])

        unique_sessions = {
            disclosure["session_ref"]
            for disclosure in all_disclosures
        }

        return {
            "entity": entity_id,
            "total_facts": len(related_facts),
            "total_disclosures": len(all_disclosures),
            "unique_sessions": len(unique_sessions)
        }


    def display_graph(self):

        print("\n--- KNOWLEDGE GRAPH ---")

        print("\nEntities:")

        for entity_id, attributes in self.graph.nodes(data=True):
            print(entity_id, attributes)

        print("\nFacts and Disclosure History:")

        for source, target, attributes in self.graph.edges(data=True):
            print(
                source,
                "--",
                attributes["relationship"],
                "-->",
                target,
                "| Sensitivity:",
                attributes["sensitivity"]
)

            for disclosure in attributes["disclosures"]:
                print("  Disclosure:", disclosure)

        print("\nTotal entities:", self.graph.number_of_nodes())
        print("Total facts:", self.graph.number_of_edges())
