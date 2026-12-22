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
    error = None
    has_submitted = False
    fired_rules_view = []
    intermediate_found = []
    final_found = []
    how_details = {}

    if request.method == "POST":
        has_submitted = True
        selected_facts = set(request.form.getlist("facts"))

        if not selected_facts:
            error = "Centang minimal satu pilihan terlebih dahulu."
        else:
            working_memory, fired_rules = engine.run(selected_facts)

            intermediate_found = [
                {"code": code, "desc": kb.intermediate_conclusions[code]}
                for code in kb.intermediate_conclusions
                if code in working_memory
            ]

            final_found = [
                {
                    "code": code,
                    "name": kb.final_conclusions[code]["name"],
                    "advice": kb.final_conclusions[code]["advice"],
                    "desc_code": engine.describe_code(code),
                }
                for code in kb.final_conclusions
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
        error=error,
        intermediate_found=intermediate_found,
        final_found=final_found,
        fired_rules=fired_rules_view,
        how_details=how_details,
    )


if __name__ == "__main__":
    app.run(debug=True)