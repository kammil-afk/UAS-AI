from pathlib import Path
from flask import Flask, render_template, request
from engine import ForwardChainingEngine, KnowledgeBase

BASE_DIR = Path(__file__).resolve().parent
RULES_PATH = BASE_DIR / "rules.json"

app = Flask(__name__)

# Kelompok pilihan yang saling berlawanan (radio button) & pilihan tambahan (checkbox)
RADIO_GROUPS = [
    {
        "name": "waktu_makan",
        "title": "1. Waktu Makan",
        "ids": ["F01", "F02"],
    },
    {
        "name": "porsi_makan",
        "title": "2. Ukuran Porsi / Energi",
        "ids": ["F03", "F04"],
    },
    {
        "name": "jenis_hidangan",
        "title": "3. Jenis Hidangan",
        "ids": ["F08", "F09"],
    },
]
CHECKBOX_IDS = ["F05", "F06", "F07", "F10"]


def load_system():
    kb = KnowledgeBase(str(RULES_PATH))
    engine = ForwardChainingEngine(kb)
    return kb, engine


@app.route("/", methods=["GET", "POST"])
def index():
    kb, engine = load_system()
    fact_map = {f["id"]: f for f in kb.facts}

    selected_facts = set()
    radio_values = {group["name"]: "" for group in RADIO_GROUPS}
    submitted = False
    intermediate_results = []
    final_results = []
    trace_steps = []
    how_per_final = []

    if request.method == "POST":
        submitted = True

        for group in RADIO_GROUPS:
            val = request.form.get(group["name"], "").strip()
            if val in group["ids"] and val in fact_map:
                radio_values[group["name"]] = val
                selected_facts.add(val)

        for fid in request.form.getlist("extra_facts"):
            if fid in CHECKBOX_IDS and fid in fact_map:
                selected_facts.add(fid)

        if selected_facts:
            working_memory, fired_rules = engine.run(selected_facts)

            intermediate_results = [
                {"code": code, "name": kb.intermediate_conclusions[code]}
                for code in kb.intermediate_conclusions
                if code in working_memory
            ]

            final_results = [
                {
                    "code": code,
                    "name": info["name"],
                    "advice": info.get("advice", ""),
                }
                for code, info in kb.final_conclusions.items()
                if code in working_memory
            ]

            for entry in fired_rules:
                trace_steps.append(
                    {
                        "step": entry["step"],
                        "rule_id": entry["rule_id"],
                        "if_desc": " AND ".join(
                            engine.describe_code(c) for c in entry["if"]
                        ),
                        "then_desc": engine.describe_code(entry["then"]),
                        "explanation": entry["explanation"],
                        "source": entry["source"],
                    }
                )

            for item in final_results:
                code = item["code"]
                how_per_final.append(
                    {
                        "title": engine.describe_code(code),
                        "lines": engine.build_how_explanation(code, fired_rules),
                    }
                )

    return render_template(
        "index.html",
        metadata=kb.metadata,
        facts=kb.facts,
        fact_map=fact_map,
        radio_groups=RADIO_GROUPS,
        checkbox_ids=CHECKBOX_IDS,
        radio_values=radio_values,
        selected_facts=selected_facts,
        selected_sorted=sorted(selected_facts),
        submitted=submitted,
        intermediate_results=intermediate_results,
        final_results=final_results,
        trace_steps=trace_steps,
        how_per_final=how_per_final,
        rules=kb.rules,
        total_intermediate=len(kb.intermediate_conclusions),
        total_final=len(kb.final_conclusions),
    )


if __name__ == "__main__":
    app.run(debug=True)