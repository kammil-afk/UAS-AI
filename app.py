from pathlib import Path
import streamlit as st
from engine import ForwardChainingEngine, KnowledgeBase

BASE_DIR = Path(__file__).resolve().parent
RULES_PATH = BASE_DIR / "rules.json"

st.set_page_config(
    page_title="Sistem Pakar Menu Harian",
    page_icon="🍽️",
    layout="centered",
)

kb = KnowledgeBase(str(RULES_PATH))
engine = ForwardChainingEngine(kb)

st.title(kb.metadata.get("title", "Sistem Pakar Menu Harian"))
if kb.metadata.get("disclaimer"):
    st.caption(kb.metadata["disclaimer"])

st.subheader("Pilih Kebutuhan & Preferensi Anda")
st.write("Centang sesuai kondisi Anda, lalu klik tombol di bawah.")

selected_facts = set()
for fact in kb.facts:
    checked = st.checkbox(f"**{fact['id']}** - {fact['question']}", key=fact["id"])
    if checked:
        selected_facts.add(fact["id"])

if st.button("Cari Rekomendasi Menu", type="primary"):
    if not selected_facts:
        st.warning("Centang minimal satu pilihan terlebih dahulu.")
    else:
        working_memory, fired_rules = engine.run(selected_facts)

        st.divider()
        st.subheader("Hasil Inferensi")

        if not fired_rules:
            st.warning("Belum ada aturan yang terpenuhi. Coba sesuaikan pilihan Anda.")
        else:
            intermediate_found = [
                code for code in kb.intermediate_conclusions if code in working_memory
            ]
            final_found = [
                code for code in kb.final_conclusions if code in working_memory
            ]

            if intermediate_found:
                st.write("**Kesimpulan Antara yang Terbentuk:**")
                for code in intermediate_found:
                    st.write(f"- **{code}**: {kb.intermediate_conclusions[code]}")

            st.write("**Rekomendasi Menu Harian:**")
            if final_found:
                for code in final_found:
                    info = kb.final_conclusions[code]
                    st.success(f"**[{code}] {info['name']}**\n\n{info['advice']}")
            else:
                st.info(
                    "Baru sampai kesimpulan antara, belum ada rekomendasi menu akhir yang cocok. "
                    "Coba tambah pilihan lauk atau porsi."
                )

            with st.expander("Lihat Penjelasan HOW (Jejak Aturan)"):
                for entry in fired_rules:
                    cond_str = " AND ".join(engine.describe_code(c) for c in entry["if"])
                    then_str = engine.describe_code(entry["then"])
                    st.markdown(
                        f"**Langkah {entry['step']} | Aturan {entry['rule_id']}**\n"
                        f"- **IF:** {cond_str}\n"
                        f"- **THEN:** {then_str}\n"
                        f"- **Alasan:** {entry['explanation']}\n"
                        f"- **Sumber:** {entry['source']}"
                    )

            if final_found:
                with st.expander("Lihat Rincian HOW per Kesimpulan Akhir"):
                    for code in final_found:
                        st.markdown(f"**Untuk mendapatkan {engine.describe_code(code)}:**")
                        for line in engine.build_how_explanation(code, fired_rules):
                            st.write(line)