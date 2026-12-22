# Sistem Pakar Rekomendasi Menu Harian Berdasarkan Kebutuhan & Preferensi

Aplikasi sistem pakar berbasis **Forward Chaining** dengan basis pengetahuan (`rules.json`) yang terpisah dari mesin inferensi (`engine.py`). Proyek ini menyediakan dua antarmuka sekaligus: **Web (Flask)** dan **CLI (Terminal)**.

> **Disclaimer:** Rekomendasi ini disusun berdasarkan prinsip gizi seimbang dan preferensi menu harian umum (lengkapi dengan air putih sekitar 8 gelas/2 liter per hari serta batasi gula bebas <10% energi, garam <5 g/hari, dan total lemak <30% energi). Bukan pengganti diagnosis maupun saran medis tenaga kesehatan.

---

## Cara Menjalankan Program

### 1. Prasyarat
- **Python 3.8 atau lebih baru** (cek dengan `python --version` atau `python3 --version`).
- Koneksi internet saat pertama kali menginstal **Flask** (antarmuka web tidak memerlukan CDN eksternal karena menggunakan CSS internal).

### 2. Struktur Folder Proyek
Pastikan susunan file berada dalam satu folder utama seperti berikut:

```text
nama-folder-proyek/
├── app.py
├── main.py
├── engine.py
├── rules.json
├── README.md
└── templates/
    └── index.html
```

### 3. Instalasi Dependensi (Flask)
Versi **CLI (`main.py`)** hanya menggunakan pustaka bawaan Python sehingga tidak membutuhkan instalasi tambahan. Untuk versi **Web (`app.py`)**, instal **Flask** melalui terminal/command prompt:

*(Opsional tapi disarankan) Buat dan aktifkan virtual environment terlebih dahulu:*

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

Kemudian instal Flask:
```bash
pip install flask
```

### 4. Menjalankan Aplikasi

#### A. Versi Web (Flask)
```bash
python app.py
```
Setelah berjalan, buka browser dan akses:
```text
[http://127.0.0.1:5000](http://127.0.0.1:5000)
```
*(Catatan: saat ini `app.py` menjalankan server dengan `app.run(debug=True)` untuk kebutuhan pengembangan/demo lokal.)*

#### B. Versi CLI (Terminal)
```bash
python main.py
```
Ikuti pertanyaan di terminal dan jawab dengan **`y`** (ya) atau **`t`** (tidak).

---

## Penjelasan Program

### Arsitektur & Komponen File
| File | Peran |
| :--- | :--- |
| **`rules.json`** | Basis pengetahuan (*knowledge base*) berisi metadata, daftar referensi, **10 fakta** (`F01`–`F10`), **5 kesimpulan antara** (`KA01`–`KA05`), **11 kesimpulan akhir** (`KE01`–`KE11`), serta **21 aturan produksi** (`R01`–`R21`). |
| **`engine.py`** | Berisi kelas `KnowledgeBase` (pemuat JSON & 3 pasangan konflik fakta) dan `ForwardChainingEngine` (mesin inferensi, validasi konflik fakta, resolusi konflik aturan, dan fasilitas penjelasan *HOW* rekursif). |
| **`app.py`** | Backend web berbasis **Flask** yang menerima input form (`GET`/`POST`), memetakan 3 grup *radio button* dan 4 *checkbox* ke himpunan fakta, menjalankan inferensi, dan mengirimkan hasilnya ke `templates/index.html`. |
| **`templates/index.html`** | Antarmuka web satu halaman berbasis **HTML5 + CSS3 internal kustom** (tanpa framework eksternal/CDN) dengan *radio button* untuk fakta yang saling eksklusif, *checkbox* untuk pilihan ganda, catatan *WHY* pada tiap fakta, tombol reset, badge status, serta panel `<details>` untuk jejak inferensi *HOW* dan daftar aturan. |
| **`main.py`** | Antarmuka berbasis teks (CLI) yang memanfaatkan `KnowledgeBase` dan `ForwardChainingEngine` yang sama, termasuk pemanggilan `engine.validate_facts()` untuk memeriksa konflik fakta. |

### Cara Kerja Mesin Inferensi (Forward Chaining)
1. **Input & Validasi Fakta:**
   Pengguna memilih kondisi/preferensi (`F01`–`F10`). Sistem memfilter fakta agar hanya kode valid yang diproses dan mencegah pemilihan pasangan fakta yang saling bertentangan (*mutually exclusive*):
   - `F01` (Waktu sarapan pagi) vs `F02` (Waktu makan siang atau malam)
   - `F03` (Kebutuhan porsi/energi lebih tinggi) vs `F04` (Kebutuhan porsi/energi lebih ringan)
   - `F08` (Preferensi hidangan berkuah/hangat) vs `F09` (Preferensi hidangan kering/tumis/panggang)

   Pada versi **Web**, pencegahan konflik dilakukan di sisi antarmuka menggunakan *radio button*. Pada versi **CLI**, pemeriksaan konflik dilakukan menggunakan fungsi `engine.validate_facts()`.
2. **Evaluasi Aturan & Resolusi Konflik:**
   Fakta awal dimasukkan ke `working_memory`. Di setiap iterasi, mesin mencari semua aturan yang seluruh kondisi `IF`-nya sudah terpenuhi dan kesimpulan `THEN`-nya belum ada di `working_memory`. Jika terdapat lebih dari satu aturan yang cocok, mesin menerapkan resolusi konflik:
   1. Aturan dengan jumlah kondisi `IF` terbanyak (paling spesifik) didahulukan.
   2. Jika jumlah kondisi sama, dipilih berdasarkan urutan aturan di `rules.json`.
3. **Pembentukan Kesimpulan & Penjelasan *WHY / HOW*:**
   Proses berlanjut hingga tidak ada lagi aturan baru yang dapat menyala. Setiap aturan yang dieksekusi dicatat ke dalam `fired_rules` sehingga program dapat menampilkan:
   - **Alasan (*WHY*):** penjelasan mengapa tiap fakta ditanyakan pada form input.
   - **Kesimpulan Antara (`KA01`–`KA05`)** yang terbentuk.
   - **Rekomendasi Menu Akhir (`KE01`–`KE11`)** beserta saran gizinya.
   - **Jejak Aturan (*HOW*):** urutan langkah `IF–THEN`, alasan logis, dan sumber rujukan gizi.
   - **Rincian *HOW* per Kesimpulan Akhir:** penelusuran rekursif dari kesimpulan akhir hingga ke aturan pendukungnya.

---

## Sumber Pengetahuan & Referensi
- **Permenkes No. 41 Tahun 2014** tentang Pedoman Gizi Seimbang
- **Permenkes No. 28 Tahun 2019** tentang Angka Kecukupan Gizi (AKG)
- **WHO – Healthy Diet** (*Health Topics*)
- **WHO – Healthy Diet Fact Sheet** (26 Januari 2026)

---

## Pengembang
- **Kammil Muhammad** (2511016310004)
- **Fardan Arfa** (2511016210026)
