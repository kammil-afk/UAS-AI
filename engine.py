import json
from typing import Dict, List, Set, Tuple


class KnowledgeBase:
    # Pasangan fakta yang saling bertentangan (tidak boleh dipilih bersamaan)
    CONFLICTING_PAIRS: List[Tuple[str, str, str]] = [
        ("F01", "F02", "Waktu sarapan pagi dan makan siang/malam"),
        ("F03", "F04", "Porsi/energi lebih tinggi dan porsi/energi lebih ringan"),
        ("F08", "F09", "Hidangan berkuah/hangat dan hidangan kering/tumis/panggang"),
    ]

    def __init__(self, filepath: str = "rules.json"):
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.metadata = data.get("metadata", {})
        self.facts: List[Dict] = data.get("facts", [])
        self.fact_map: Dict[str, str] = {
            item["id"]: item["name"] for item in self.facts
        }
        self.intermediate_conclusions: Dict[str, str] = data.get(
            "intermediate_conclusions", {}
        )
        self.final_conclusions: Dict[str, Dict[str, str]] = data.get(
            "final_conclusions", {}
        )
        self.rules: List[Dict] = data.get("rules", [])


class ForwardChainingEngine:
    def __init__(self, kb: KnowledgeBase):
        self.kb = kb

    def validate_facts(self, selected_facts: Set[str]) -> List[str]:
        """Memeriksa konflik antar fakta yang saling bertentangan."""
        errors: List[str] = []
        for f1, f2, label in self.kb.CONFLICTING_PAIRS:
            if f1 in selected_facts and f2 in selected_facts:
                errors.append(
                    f"Pilihan {f1} dan {f2} saling bertentangan ({label}). Pilih salah satu saja."
                )
        return errors

    def describe_code(self, code: str) -> str:
        if code in self.kb.fact_map:
            return f"{code} ({self.kb.fact_map[code]})"
        if code in self.kb.intermediate_conclusions:
            return f"{code} ({self.kb.intermediate_conclusions[code]})"
        if code in self.kb.final_conclusions:
            return f"{code} ({self.kb.final_conclusions[code]['name']})"
        return code

    def run(self, initial_facts: Set[str]) -> Tuple[Set[str], List[Dict]]:
        """
        Forward chaining dengan resolusi konflik:
        1. Aturan dengan jumlah kondisi IF terbanyak (paling spesifik) didahulukan.
        2. Jika jumlah kondisi sama, ikuti urutan aturan pada basis pengetahuan.
        """
        # Filter hanya fakta yang valid
        valid_facts = {f for f in initial_facts if f in self.kb.fact_map}
        working_memory: Set[str] = set(valid_facts)
        fired_rules: List[Dict] = []
        fired_rule_ids: Set[str] = set()

        step = 1
        while True:
            applicable_rules = [
                rule
                for rule in self.kb.rules
                if rule["id"] not in fired_rule_ids
                and all(cond in working_memory for cond in rule["if"])
                and rule["then"] not in working_memory
            ]

            if not applicable_rules:
                break

            applicable_rules.sort(
                key=lambda r: (-len(r["if"]), self.kb.rules.index(r))
            )
            selected_rule = applicable_rules[0]

            working_memory.add(selected_rule["then"])
            fired_rule_ids.add(selected_rule["id"])

            fired_rules.append(
                {
                    "step": step,
                    "rule_id": selected_rule["id"],
                    "if": list(selected_rule["if"]),
                    "then": selected_rule["then"],
                    "explanation": selected_rule.get("explanation", ""),
                    "source": selected_rule.get("source", "-"),
                }
            )
            step += 1

        return working_memory, fired_rules

    def build_how_explanation(
        self,
        target_code: str,
        fired_rules: List[Dict],
        visited: Set[str] = None,
        depth: int = 0,
    ) -> List[str]:
        if visited is None:
            visited = set()

        indent = "  " * depth
        lines: List[str] = []
        for entry in fired_rules:
            if entry["then"] == target_code and entry["rule_id"] not in visited:
                visited.add(entry["rule_id"])
                cond_desc = ", ".join(self.describe_code(c) for c in entry["if"])
                then_desc = self.describe_code(entry["then"])
                lines.append(
                    f"{indent}Aturan {entry['rule_id']}: JIKA [{cond_desc}] "
                    f"MAKA [{then_desc}] (Sumber: {entry['source']})"
                )
                for cond in entry["if"]:
                    lines.extend(
                        self.build_how_explanation(cond, fired_rules, visited, depth + 1)
                    )
        return lines