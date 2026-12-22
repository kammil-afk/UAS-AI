# Sistem Pakar Rekomendasi Menu Harian Berdasarkan Kebutuhan & Preferensi

Aplikasi sistem pakar berbasis **Forward Chaining** dengan basis pengetahuan (`rules.json`) yang terpisah dari mesin inferensi. Proyek ini menyediakan dua antarmuka sekaligus: **Web (Flask)** dan **CLI (Terminal)**.

> **Disclaimer:** Rekomendasi ini disusun berdasarkan prinsip gizi seimbang dan preferensi menu harian umum; bukan pengganti diagnosis maupun saran medis tenaga kesehatan.

---

## Cara Menjalankan Program

### 1. Prasyarat
- **Python 3.8 atau lebih baru** (cek dengan `python --version` atau `python3 --version`).
- Koneksi internet saat pertama kali menginstal Flask (dan untuk memuat Bootstrap CDN pada tampilan web).

### 2. Struktur Folder Proyek
Pastikan susunan file berada dalam satu folder utama seperti berikut:

```text
nama-folder-proyek/
├── app.py
├── main.py
├── engine.py
├── rules.json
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
Untuk menonaktifkan mode *debug* saat deployment, jalankan dengan environment variable `FLASK_DEBUG=0`:
- **Windows (CMD):** `set FLASK_DEBUG=0 && python app.py`
- **Windows (PowerShell):** `$env:FLASK_DEBUG="0"; python app.py`
- **macOS / Linux:** `FLASK_DEBUG=0 python3 app.py`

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
| **`rules.json`** | Basis pengetahuan (*knowledge base*) yang berisi metadata, daftar fakta (`F01`–`F10`), kesimpulan antara (`KA01`–`KA04`), kesimpulan akhir (`KE01`–`KE09`), serta aturan produksi (`R01`–`R18` atau lebih jika ditambahkan aturan *fallback*). |
| **`engine.py`** | Berisi kelas `KnowledgeBase` (pemuat data & aturan konflik fakta) dan `ForwardChainingEngine` (mesin inferensi, validasi, resolusi konflik, dan fasilitas penjelasan *HOW*). |
| **`app.py`** | Backend web berbasis **Flask** yang menerima input form, menggabungkan grup radio & checkbox, memvalidasi konflik fakta, menjalankan inferensi, dan mengirimkan hasilnya ke `templates/index.html`. |
| **`templates/index.html`** | Antarmuka web berbasis **Bootstrap 5** dengan pengelompokan input (*radio button* untuk fakta yang saling eksklusif dan *checkbox* untuk pilihan ganda), tombol reset, badge status, serta panel `<details>` untuk jejak inferensi. |
| **`main.py`** | Antarmuka berbasis teks (CLI) yang memanfaatkan `KnowledgeBase` dan `ForwardChainingEngine` yang sama. |

### Cara Kerja Mesin Inferensi (Forward Chaining)
1. **Input & Validasi Fakta:**
   Pengguna memilih kondisi/preferensi (`F01`–`F10`). Sistem terlebih dahulu memfilter fakta agar hanya kode valid yang diproses, lalu memeriksa konflik fakta yang saling bertentangan (*mutually exclusive*):
   - `F01` (Sarapan pagi) vs `F02` (Makan siang/malam)
   - `F03` (Porsi/energi lebih tinggi) vs `F04` (Porsi/energi lebih ringan)
   - `F08` (Hidangan berkuah/hangat) vs `F09` (Hidangan kering/tumis/panggang)
2. **Evaluasi Aturan & Resolusi Konflik:**
   Fakta awal dimasukkan ke `working_memory`. Di setiap iterasi, mesin mencari semua aturan yang seluruh kondisi `IF`-nya sudah terpenuhi dan kesimpulan `THEN`-nya belum ada di `working_memory`. Jika terdapat lebih dari satu aturan yang cocok, mesin menerapkan resolusi konflik:
   1. Aturan dengan jumlah kondisi `IF` terbanyak (paling spesifik) didahulukan.
   2. Jika jumlah kondisi sama, dipilih berdasarkan urutan aturan di `rules.json`.
3. **Pembentukan Kesimpulan & Penjelasan *HOW*:**
   Proses berlanjut hingga tidak ada lagi aturan baru yang dapat menyala. Setiap aturan yang dieksekusi dicatat ke dalam `fired_rules` sehingga program dapat menampilkan:
   - **Kesimpulan Antara (`KA`)** yang terbentuk.
   - **Rekomendasi Menu Akhir (`KE`)** beserta saran gizinya.
   - **Jejak Aturan (*HOW*):** urutan langkah `IF–THEN`, alasan logis, dan sumber rujukan gizi (Permenkes No. 41 Tahun 2014, Permenkes No. 28 Tahun 2019, WHO Healthy Diet).
   - **Rincian *HOW* per Kesimpulan Akhir:** penelusuran rekursif dari kesimpulan akhir hingga ke aturan pendukungnya.