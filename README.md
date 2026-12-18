# Information Retrieval: Indonesian Porter Stemmer (Tala) & Query Likelihood LM

[![IR Pipeline CI](https://github.com/cheese-voyager/Information-Retrieval-Using-TALA-and-Dirichlet-Smoothing/actions/workflows/ci.yml/badge.svg)](https://github.com/cheese-voyager/Information-Retrieval-Using-TALA-and-Dirichlet-Smoothing/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-2563EB)
![GUI](https://img.shields.io/badge/GUI-PyQt5-1E3A8A)
![Method](https://img.shields.io/badge/Retrieval-Dirichlet%20LM-0F766E)

Aplikasi temu balik dokumen (*Information Retrieval*) berbahasa Indonesia berbasis desktop (PyQt5) yang menggabungkan algoritma **Porter Stemmer Bahasa Indonesia (Tala)** untuk normalisasi morfologi dan **Query Likelihood Language Model dengan Dirichlet Smoothing** untuk pemeringkatan relevansi dokumen lintas format (`.txt`, `.pdf`, `.docx`, `.doc`).

---

## Arsitektur & Alur Sistem

```mermaid
flowchart LR
    A["Dokumen (.txt, .pdf, .docx, .doc)"] --> B["reader.py"]
    B --> C["preprocessing.py + stemmer_tala.py"]
    C --> D["retrieval.py (LMIndex)"]
    D --> E["main.py (PyQt5 GUI)"]
    D --> F["evaluasi_ir.py (Tuning mu & Metrik IR)"]
    F --> E
```

---

## Fitur Utama

| Tab GUI (`main.py`) | Fungsi Utama | Modul Terkait |
| :--- | :--- | :--- |
| **1. Hasil Pencarian** | Pencarian query real-time dengan pengaturan parameter `mu` Dirichlet, cuplikan teks, dan skor `log P(Q\|D)` | `retrieval.py`, `main.py` |
| **2. Preprocessing** | Inspeksi transparan 4 tahap preprocessing: *case folding*, *tokenizing*, *filtering* stopword, dan *stemming* per langkah | `preprocessing.py`, `stemmer_tala.py` |
| **3. Perhitungan** | Matriks term-dokumen (`f(t,D)`, `P(t\|C)`, `P(t\|D)`, kontribusi `log P(t\|D)`) dan rincian substitusi rumus per term | `retrieval.py`, `main.py` |
| **4. Evaluasi IR & Tuning mu** | Evaluasi otomatis `MAP`, `P@10`, `P@50`, `NDCG@10`, serta pencarian nilai `mu` optimal untuk diterapkan ke pencarian | `evaluasi_ir.py`, `main.py` |

---

## Quick Start

Repositori ini sengaja mengabaikan folder dokumen (`dokumen_500/`, `dokumen_contoh/`, `*.docx`, `*.pdf`) melalui `.gitignore` agar koleksi pribadi tetap aman. Anda dapat langsung membuat 500 dokumen uji sintetik secara lokal menggunakan skrip generator yang tersedia.

### 1. Clone dan Siapkan Environment

```bash
git clone https://github.com/cheese-voyager/Information-Retrieval-Using-TALA-and-Dirichlet-Smoothing.git
cd Information-Retrieval-Using-TALA-and-Dirichlet-Smoothing

python -m venv .env
```

Aktifkan virtual environment:

- **Windows (PowerShell)**:
  ```powershell
  .\.env\Scripts\Activate.ps1
  ```
- **Linux / macOS**:
  ```bash
  source .env/bin/activate
  ```

Pasang seluruh dependensi:

```bash
pip install -r requirements.txt
```

### 2. Generate 500 Dokumen Uji

```bash
python generate_500_dokumen.py
```

Perintah di atas membuat folder `dokumen_500/` berisi **500 dokumen berbahasa Indonesia** yang tersebar merata pada 10 topik (167 `.txt`, 167 `.docx`, dan 166 `.pdf`).

### 3. Jalankan Aplikasi GUI

```bash
python main.py dokumen_500
```

Atau jalankan tanpa argumen lalu klik **Pilih Folder...** di toolbar atas untuk memilih folder dokumen Anda sendiri.

---

## Detail Teknis & Formulasi

<details>
<summary><b>1. Formulasi Query Likelihood LM + Dirichlet Smoothing</b></summary>

Model bahasa memeringkatkan dokumen $D$ berdasarkan peluang model dokumen tersebut menghasilkan query $Q$:

1. **Peluang Koleksi** untuk term $t$:
   $$P(t \mid C) = \frac{cf(t)}{|C|}$$
2. **Peluang Term pada Dokumen** dengan *Dirichlet prior smoothing* ($\mu > 0$):
   $$P(t \mid D) = \frac{f(t, D) + \mu \cdot P(t \mid C)}{|D| + \mu}$$
3. **Skor Logaritmik Dokumen** terhadap query $Q$:
   $$\text{skor}(Q, D) = \sum_{t \in Q} qtf(t) \cdot \ln P(t \mid D)$$

Term query dengan $cf(t) = 0$ di seluruh koleksi diabaikan agar tidak menghasilkan $\ln(0)$ dan tidak mengubah urutan peringkat.

</details>

<details>
<summary><b>2. Tahapan Preprocessing & Porter Stemmer (Tala)</b></summary>

1. **Case Folding**: mengubah seluruh teks menjadi huruf kecil (`teks.lower()`).
2. **Tokenizing**: mengekstrak kata alfabetik `[a-z]+` dan membuang angka serta tanda baca.
3. **Filtering**: menghapus *stopword* bahasa Indonesia dari `PySastrawi` dan token berpanjang kurang dari 2 huruf.
4. **Stemming (`stemmer_tala.py`)**: menerapkan aturan Porter untuk bahasa Indonesia (penghapusan partikel `-kah`, `-lah`, `-pun`, kata ganti milik `-ku`, `-mu`, `-nya`, akhiran turunan `-kan`, `-an`, `-i`, serta awalan orde pertama dan kedua) dengan syarat ukuran minimum vokal.

</details>

<details>
<summary><b>3. Hasil Evaluasi IR pada 500 Dokumen</b></summary>

Pengujian otomatis menggunakan `evaluasi_ir.py` pada 500 dokumen (40.182 token kata dasar, 10 query uji lintas topik) dengan kandidat $\mu \in \{1, 5, 10, 25, 50, 100, 250, 500\}$:

| Parameter `mu` | MAP | P@10 | P@50 | NDCG@10 | Skor Relevansi (/10) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `1.0` | `1.0000` | `1.0000` | `1.0000` | `1.0000` | `10.0` |
| `5.0` | `1.0000` | `1.0000` | `1.0000` | `1.0000` | `10.0` |
| `10.0` | `1.0000` | `1.0000` | `1.0000` | `1.0000` | `10.0` |
| **`25.0` (Optimal)** | **`1.0000`** | **`1.0000`** | **`1.0000`** | **`1.0000`** | **`10.0`** |
| `50.0` | `1.0000` | `1.0000` | `1.0000` | `1.0000` | `10.0` |
| `100.0` | `1.0000` | `1.0000` | `1.0000` | `1.0000` | `10.0` |
| `250.0` | `1.0000` | `1.0000` | `1.0000` | `1.0000` | `10.0` |
| `500.0` | `1.0000` | `1.0000` | `1.0000` | `1.0000` | `10.0` |

</details>

---

## Struktur Repositori

```text
.
├── .github/workflows/ci.yml   # GitHub Actions CI: syntax check & verifikasi pipeline 500 dokumen
├── .gitignore                 # Mengabaikan .env, folder dokumen, berkas .pdf/.docx/.doc, dan cache
├── evaluasi_ir.py             # Evaluasi MAP, P@10, P@50, NDCG@10, serta tuning parameter mu
├── generate_500_dokumen.py    # Generator korpus uji 500 dokumen (.txt, .docx, .pdf)
├── main.py                    # Antarmuka grafis PyQt5 (4 tab)
├── preprocessing.py           # Pipeline preprocessing teks bahasa Indonesia
├── reader.py                  # Pembaca dokumen .txt, .pdf, .docx, dan .doc
├── requirements.txt           # Daftar dependensi Python
├── retrieval.py               # Indeks & mesin perangkingan Query Likelihood LM + Dirichlet
└── stemmer_tala.py            # Implementasi Porter Stemmer Bahasa Indonesia (Tala)
```
