# GEMINI.md — Instruksi & Konteks Proyek Mini-RAG

## Ringkasan Proyek
- **Proyek:** Proyek 12 — Mini-RAG (Asisten Tanya-Jawab Regulasi Digital & Pedoman Pendidikan Tinggi)
- **Kelompok:** Kelompok 1 (tentatif) — Umar, Nur Amalia, Fina, Rizqi, Daffarel
- **Repositori:** `https://github.com/LorrdX/mini_RAG`
- **Branch aktif:** hanya `main` (aturan wajib: **1 file = 1 orang**)

## Spesifikasi Korpus & Pipeline
- **Korpus aktif:** 20 PDF (D01–D20), hasil ekstraksi di `data/processed/teks/`.
- **Hasil chunking terbaru** (setelah pembersihan OCR D11 & D17):
  - `data/processed/chunks_300.jsonl`: **1.545 chunk**
  - `data/processed/chunks_600.jsonl`: **777 chunk**
- **Model embedding:** `BAAI/bge-m3` (`HF_HOME=D:\hf_cache`)
- **Indeks vektor lokal (di-ignore Git):** `data/index/chroma_db/` (ChromaDB, `hnsw:space=cosine`)
- **Ambang penolakan awal (`--min-skor`):** **0.55** (draf sementara untuk kalibrasi ulang pada 30 soal uji penuh)
- **Backup lokal (di-ignore Git):** `data/backup_ocr/` (salinan OCR asli D11/D17, `fix_ocr_uu.py`, dan `ocr_audit_report.txt`)

## Pembagian Kepemilikan File (1 File = 1 Orang)
- **Umar:** `src/index.py`, `src/search.py`, `requirements.txt`, `.gitignore`, `GEMINI.md`, `docs/HANDOFF_STATE.md`, `docs/LOG_KONTRIBUSI.md`, `docs/LOG_PROMPT_AI.md`
- **Nur Amalia:** `docs/metadata_korpus.csv`
- **Fina:** `eval/soal_uji.csv`
- **Rizqi:** `docs/format_sitasi.md`
- **Daffarel:** `eval/hasil_demo_pekan12.txt`

## Aturan Kerja Git
1. Selalu `git pull origin main` sebelum mulai mengedit.
2. Jangan gunakan `git add .` dan jangan pernah `git push --force`.
3. Commit hanya file bagian sendiri, lalu jalankan `git pull --rebase origin main` dan `git push origin main`.
