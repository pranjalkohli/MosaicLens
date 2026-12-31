
import networkx as nx
from datetime import datetime, timezone


class KnowledgeGraph:



    def detect_fact_combinations(self, entity_id):

        if entity_id not in self.graph:
            raise ValueError("Entity does not exist")

        connected_facts = []

        edges = list(
            self.graph.in_edges(entity_id, data=True)
        ) + list(
            self.graph.out_edges(entity_id, data=True)
        )

        for source, target, attributes in edges:

            if not attributes["disclosures"]:
                continue

            connected_facts.append({
                "source": source,
                "target": target,
                "relationship": attributes["relationship"],
                "sensitivity": attributes["sensitivity"]
            })

        combinations = []

        for i in range(len(connected_facts)):

            for j in range(i + 1, len(connected_facts)):

                combinations.append({
                    "fact_1": connected_facts[i],
                    "fact_2": connected_facts[j]
                })

        return combinations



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

        if not any(
            fact["fact_id"] == fact_id
    for fact in fact_details
):
         fact_details.append({
            "fact_id": fact_id,
            "relationship": data["relationship"],
            "sensitivity": data.get("sensitivity", "internal")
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
        session_ref,
        fact_id=None
    ):

        if source not in self.graph or target not in self.graph:
            raise ValueError("Entity does not exist")

        if not self.graph.has_edge(source, target):
            raise ValueError("Relationship does not exist")

        matching_edge = None

        for key, attributes in self.graph[source][target].items():
            if attributes["relationship"] == relationship:
                matching_edge = key
                break

        if matching_edge is None:
            raise ValueError("Relationship does not exist")

        disclosures = self.graph[source][target][matching_edge]["disclosures"]

        if any(
            d["disclosure_ref"] == disclosure_ref
            and d.get("fact_id") == fact_id
            for d in disclosures
        ):
            return False

        disclosures.append({
            "disclosure_ref": disclosure_ref,
            "session_ref": session_ref,
            "fact_id": fact_id,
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

    def ingest_extracted_data(self, ai_output, session_ref):

        if not isinstance(ai_output, dict):
            raise ValueError("AI output must be a dictionary")

        if ai_output.get("schema_version") != "1.0":
            raise ValueError("Unsupported schema version")

        entities = ai_output.get("entities", [])
        facts = ai_output.get("facts", [])

        mention_map = {}

        for entity in entities:
            mention_id = entity["mention_id"]
            entity_type = entity["type"]
            label = entity["label"]

            existing_id = None

            for node_id, data in self.graph.nodes(data=True):
                if (
                    data.get("entity_type") == entity_type
                    and data.get("label", "").casefold() == label.casefold()
                ):
                    existing_id = node_id
                    break

            if existing_id is None:
                entity_id = f"{entity_type}_{label.strip().lower().replace(' ', '_')}"

                if entity_id in self.graph:
                    entity_id = f"{entity_id}_{len(self.graph.nodes)}"

                self.add_entity(entity_id, entity_type, label)
            else:
                entity_id = existing_id

            mention_map[mention_id] = entity_id

        processed_facts = 0

        for fact in facts:
            source = mention_map[fact["subject"]]
            target = mention_map[fact["object"]]
            relationship = fact["predicate"]
            source_id = fact["source_id"]
            fact_id = fact["fact_id"]
            sensitivity = fact.get("suggested_sensitivity", "internal")

            self.add_relationship(
                source,
                target,
                relationship,
                sensitivity
            )

            self.add_disclosure(
                source,
                target,
                relationship,
                source_id,
                session_ref,
                fact_id=fact_id
            )

            processed_facts += 1

        return {
            "entities_processed": len(mention_map),
            "facts_processed": processed_facts
        }

    def validate_reverse_inferences(self, inference_output):

        if not isinstance(inference_output, dict):
            raise ValueError("Inference output must be a dictionary")

        if inference_output.get("schema_version") != "1.0":
            raise ValueError("Unsupported schema version")

        inferences = inference_output.get("inferences", [])

        if not isinstance(inferences, list):
            raise ValueError("Inferences must be a list")

        fact_provenance = {}

        for source, target, key, data in self.graph.edges(keys=True, data=True):

            for disclosure in data.get("disclosures", []):

                fact_id = disclosure.get("fact_id")

                if fact_id:
                    fact_provenance.setdefault(fact_id, set()).add(
                        disclosure["disclosure_ref"]
                    )

        accepted = []
        rejected = []

        for inference in inferences:

            supporting_facts = inference.get("supporting_fact_ids", [])
            claimed_sources = set(inference.get("source_ids", []))

            if not supporting_facts or not claimed_sources:
                rejected.append({
                    "inference_id": inference.get("inference_id"),
                    "reason": "Missing supporting facts or source IDs"
                })
                continue

            if not isinstance(inference.get("confidence"), (int, float)):
                rejected.append({
                    "inference_id": inference.get("inference_id"),
                    "reason": "Invalid confidence"
                })
                continue

            if not 0 <= inference["confidence"] <= 1:
                rejected.append({
                    "inference_id": inference.get("inference_id"),
                    "reason": "Confidence must be between 0 and 1"
                })
                continue

            missing_facts = [
                fact_id for fact_id in supporting_facts
                if fact_id not in fact_provenance
            ]

            if missing_facts:
                rejected.append({
                    "inference_id": inference.get("inference_id"),
                    "reason": "Unknown supporting fact IDs",
                    "missing_facts": missing_facts
                })
                continue

            actual_sources = set()

            for fact_id in supporting_facts:
                actual_sources.update(fact_provenance[fact_id])

            if not claimed_sources.issubset(actual_sources):
                rejected.append({
                    "inference_id": inference.get("inference_id"),
                    "reason": "Source IDs do not match graph provenance"
                })
                continue

            accepted.append({
                "inference_id": inference.get("inference_id"),
                "inferred_information": inference.get("inferred_information"),
                "supporting_fact_ids": supporting_facts,
                "source_ids": sorted(claimed_sources),
                "confidence": inference["confidence"]
            })

        return {
            "accepted": accepted,
            "rejected": rejected
        }


    
    def assess_inference_risk(self, inference):

        supporting_fact_ids = inference.get("supporting_fact_ids", [])
        confidence = inference.get("confidence", 0)

        if not supporting_fact_ids:
            raise ValueError("Inference must contain supporting facts")

        if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
            raise ValueError("Invalid inference confidence")

        sensitivity_weights = {
            "public": 0,
            "internal": 10,
            "confidential": 25,
            "restricted": 40
        }

        fact_details = []
        source_ids = set()

        for source, target, key, data in self.graph.edges(keys=True, data=True):

            for disclosure in data.get("disclosures", []):

                fact_id = disclosure.get("fact_id")

                if fact_id in supporting_fact_ids:

                    fact_details.append({
                        "fact_id": fact_id,
                        "relationship": data["relationship"],
                        "sensitivity": data.get("sensitivity", "internal")
                    })

                    source_ids.add(disclosure["disclosure_ref"])

        found_fact_ids = {
            fact["fact_id"] for fact in fact_details
        }

        missing_fact_ids = set(supporting_fact_ids) - found_fact_ids

        if missing_fact_ids:
            raise ValueError(
                f"Unknown supporting facts: {sorted(missing_fact_ids)}"
            )

        highest_sensitivity = max(
            sensitivity_weights[fact["sensitivity"]]
            for fact in fact_details
        )

        confidence_score = confidence * 20

        unique_relationships = {
            fact["relationship"] for fact in fact_details
        }

        combination_score = min(
            max(len(unique_relationships) - 1, 0) * 10,
            30
        )

        source_score = min(max(len(source_ids) - 1, 0) * 5, 15)

        risk_score = min(
            round(
                highest_sensitivity
                + confidence_score
                + combination_score
                + source_score
            ),
            100
        )

        if risk_score >= 70:
            risk_level = "CRITICAL"
        elif risk_score >= 45:
            risk_level = "HIGH"
        elif risk_score >= 20:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        return {
            "inference_id": inference.get("inference_id"),
            "risk_score": risk_score,
            "risk_level": risk_level,
            "confidence": confidence,
            "supporting_facts": fact_details,
            "source_count": len(source_ids)
        }


    def assess_inference_with_public_context(self, inference, public_assessment):

        risk = self.assess_inference_risk(inference)

        if not isinstance(public_assessment, dict):
            raise ValueError("Invalid public assessment")

        is_public = public_assessment.get("is_public", False)

        if not isinstance(is_public, bool):
            raise ValueError("is_public must be a boolean")

        original_score = risk["risk_score"]

        if is_public:
            risk["public_information_found"] = True
            risk["public_evidence_count"] = public_assessment.get(
                "public_evidence_count", 0
            )

            risk["risk_score"] = max(0, original_score - 15)

        else:
            risk["public_information_found"] = False
            risk["public_evidence_count"] = 0

        score = risk["risk_score"]

        if score >= 70:
            risk["risk_level"] = "CRITICAL"
        elif score >= 45:
            risk["risk_level"] = "HIGH"
        elif score >= 20:
            risk["risk_level"] = "MEDIUM"
        else:
            risk["risk_level"] = "LOW"

        return risk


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

            for disclosure in attributes.get("disclosures", []):
                print("  Disclosure:", disclosure)

        print("\nTotal entities:", self.graph.number_of_nodes())
        print("Total facts:", self.graph.number_of_edges())

    
    def export_visualization_data(self):
        """
        Export knowledge graph data in a format suitable
        for frontend visualization.
        """

        nodes = []

        for entity_id, attributes in self.graph.nodes(data=True):
            nodes.append({
                "id": str(entity_id),
                "label": attributes.get("label", entity_id),
                "type": attributes.get("entity_type", "unknown")
            })

        edges = []

        for source, target, key, attributes in self.graph.edges(
            keys=True, data=True
        ):
            edges.append({
                "id": f"{source}_{target}_{key}",
                "source": str(source),
                "target": str(target),
                "label": attributes.get("relationship", "related_to"),
                "sensitivity": attributes.get("sensitivity", "internal"),
                "disclosure_count": len(
                    attributes.get("disclosures", [])
                )
            })

        return {
            "nodes": nodes,
            "edges": edges,
            "total_entities": len(nodes),
            "total_relationships": len(edges)
        }
    def create_security_decision(self, risk_assessment):

        if not isinstance(risk_assessment, dict):
            raise ValueError("Risk assessment must be a dictionary")

        risk_level = risk_assessment.get("risk_level")
        risk_score = risk_assessment.get("risk_score")

        if risk_level not in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}:
            raise ValueError("Invalid risk level")

        if not isinstance(risk_score, (int, float)) or isinstance(risk_score, bool):
            raise ValueError("Invalid risk score")

        if not 0 <= risk_score <= 100:
            raise ValueError("Risk score must be between 0 and 100")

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
            "supporting_facts": risk_assessment.get("supporting_facts", []),
            "public_information_found": risk_assessment.get(
                "public_information_found", False
            )
        }

        

        for disclosure in attributes["disclosures"]:
                print("  Disclosure:", disclosure)

        print("\nTotal entities:", self.graph.number_of_nodes())
        print("Total facts:", self.graph.number_of_edges())
