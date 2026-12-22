import os
from pathlib import Path
from flask import Flask, render_template, request
from engine import ForwardChainingEngine, KnowledgeBase

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
RULES_PATH = BASE_DIR / "rules.json"

kb = KnowledgeBase(str(RULES_PATH))
engine = ForwardChainingEngine(kb)


@app.route("/", methods=["GET", "POST"])
def index():
    selected_facts = set()
    errors = []
    has_submitted = False
    fired_rules_view = []
    intermediate_found = []
    final_found = []
    how_details = {}

    if request.method == "POST":
        has_submitted = True

        # Gabungkan checkbox (facts) dengan masing-masing grup radio button
        raw_facts = set(request.form.getlist("facts"))
        for group in ("waktu_makan", "porsi", "jenis_hidangan"):
            val = request.form.get(group)
            if val:
                raw_facts.add(val)

        # Filter hanya fakta valid yang ada di rules.json
        selected_facts = {f for f in raw_facts if f in kb.fact_map}

        if not selected_facts:
            errors.append("Pilih minimal satu kondisi atau preferensi terlebih dahulu.")
        else:
            conflict_errors = engine.validate_facts(selected_facts)
            if conflict_errors:
                errors.extend(conflict_errors)
            else:
                working_memory, fired_rules = engine.run(selected_facts)

                intermediate_found = [
                    {"code": code, "desc": kb.intermediate_conclusions[code]}
                    for code in sorted(kb.intermediate_conclusions.keys())
                    if code in working_memory
                ]

                final_found = [
                    {
                        "code": code,
                        "name": kb.final_conclusions[code]["name"],
                        "advice": kb.final_conclusions[code]["advice"],
                        "desc_code": engine.describe_code(code),
                    }
                    for code in sorted(kb.final_conclusions.keys())
                    if code in working_memory
                ]

                for entry in fired_rules:
                    cond_str = " AND ".join(engine.describe_code(c) for c in entry["if"])
                    then_str = engine.describe_code(entry["then"])
                    fired_rules_view.append({
                        "step": entry["step"],
                        "rule_id": entry["rule_id"],
                        "if_str": cond_str,
                        "then_str": then_str,
                        "then_type": "KE" if entry["then"].startswith("KE") else "KA",
                        "explanation": entry["explanation"],
                        "source": entry["source"],
                    })

                for item in final_found:
                    how_details[item["code"]] = engine.build_how_explanation(
                        item["code"], fired_rules
                    )

    return render_template(
        "index.html",
        metadata=kb.metadata,
        facts=kb.facts,
        selected_facts=selected_facts,
        has_submitted=has_submitted,
        errors=errors,
        intermediate_found=intermediate_found,
        final_found=final_found,
        fired_rules=fired_rules_view,
        how_details=how_details,
    )


if __name__ == "__main__":
    is_debug = os.getenv("FLASK_DEBUG", "1") == "1"
    app.run(debug=is_debug)