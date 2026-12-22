from pathlib import Path
from engine import ForwardChainingEngine, KnowledgeBase

BASE_DIR = Path(__file__).resolve().parent
RULES_PATH = BASE_DIR / "rules.json"


def ask_facts(kb: KnowledgeBase) -> set:
    print("\n=== TANYA JAWAB KEBUTUHAN & PREFERENSI MENU HARIAN ===")
    print("Jawab dengan 'y' (ya) atau 't' (tidak).\n")

    selected_facts = set()
    for fact in kb.facts:
        while True:
            ans = input(f"{fact['id']} - {fact['question']} (y/t): ").strip().lower()
            if ans in ("y", "ya", "1"):
                selected_facts.add(fact["id"])
                break
            if ans in ("t", "tidak", "0"):
                break
            print("Input tidak valid. Masukkan 'y' atau 't'.")

    return selected_facts


def main():
    kb = KnowledgeBase(str(RULES_PATH))
    engine = ForwardChainingEngine(kb)

    print("=" * 64)
    print(kb.metadata.get("title", "SISTEM PAKAR"))
    print("=" * 64)
    print("Catatan:", kb.metadata.get("disclaimer", ""))

    initial_facts = ask_facts(kb)

    if not initial_facts:
        print("\n[PERINGATAN]")
        print("  - Tidak ada fakta yang dipilih. Silakan jalankan ulang dan pilih minimal satu kondisi.")
        return

    conflict_errors = engine.validate_facts(initial_facts)
    if conflict_errors:
        print("\n[PERINGATAN KONFLIK FAKTA]")
        for err in conflict_errors:
            print(f"  - {err}")
        return

    working_memory, fired_rules = engine.run(initial_facts)

    print("\n=== HASIL INFERENSI ===")
    if not fired_rules:
        print("Belum ada aturan yang terpenuhi berdasarkan fakta yang dimasukkan.")
        return

    intermediate_found = [
        code
        for code in sorted(kb.intermediate_conclusions.keys())
        if code in working_memory
    ]
    final_found = [
        code
        for code in sorted(kb.final_conclusions.keys())
        if code in working_memory
    ]

    if intermediate_found:
        print("\nKesimpulan Antara yang Terbentuk:")
        for code in intermediate_found:
            print(f"  - {code}: {kb.intermediate_conclusions[code]}")

    print("\nRekomendasi Menu Harian (Kesimpulan Akhir):")
    if final_found:
        for code in final_found:
            info = kb.final_conclusions[code]
            print(f"  * [{code}] {info['name']}")
            print(f"    Saran: {info['advice']}")
    else:
        print("  - Belum mencapai kesimpulan akhir menu.")

    print("\n=== PENJELASAN HOW (JEJAK ATURAN YANG DIPAKAI) ===")
    for entry in fired_rules:
        cond_str = " AND ".join(engine.describe_code(c) for c in entry["if"])
        then_str = engine.describe_code(entry["then"])
        print(f"Langkah {entry['step']} | Aturan {entry['rule_id']}:")
        print(f"  IF     : {cond_str}")
        print(f"  THEN   : {then_str}")
        print(f"  Alasan : {entry['explanation']}")
        print(f"  Sumber : {entry['source']}")

    if final_found:
        print("\n=== RINCIAN HOW PER KESIMPULAN AKHIR ===")
        for code in final_found:
            print(f"\nUntuk mendapatkan {engine.describe_code(code)}:")
            for line in engine.build_how_explanation(code, fired_rules):
                print(f"  {line}")


if __name__ == "__main__":
    main()