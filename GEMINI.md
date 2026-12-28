# GEMINI.md — Konteks Proyek 12 Mini-RAG

## Identitas Proyek
- Mata Kuliah: Kecerdasan Artifisial (Semester 3), dosen: Taryadi, M.Cs
- Kelompok: Kelompok 1 (tentatif) — Umar Achmad Nahdi, Nur Amalia, Daffarel, Fina, Rizqi
- Tujuan: Asisten tanya-jawab dokumen regulasi digital & pedoman AI pendidikan tinggi untuk mahasiswa, wajib menyertakan sitasi (`[ID_DOK] nama_berkas (hal. X-Y)`) dan berani menolak bila tidak ada di korpus / skor kemiripan rendah.
- Path lokal: `D:\Tugas kuliah\SEMESTER 3\AI\mini-rag`
- Repo GitHub: `https://github.com/LorrdX/mini_RAG.git`

## Korpus & Stack Terkunci
- Korpus: 20 PDF publik (`D01`–`D20`). `D17` sudah diganti dari `Perpres_39_2019.pdf` (dicabut) ke `UU_28_2026.pdf` (Satu Data Indonesia, berlaku 2026-11-03).
- Chunking final (tokenizer `BAAI/bge-m3`):
  - `data/processed/chunks_300.jsonl`: 1.553 chunk, 20 dok, `kat_kosong: 0` (300/overlap 50)
  - `data/processed/chunks_600.jsonl`: 779 chunk, 20 dok, `kat_kosong: 0` (600/overlap 100)
- Catatan OCR: `D01` (`SE_Menkominfo_9_2023.pdf`, 10 hal., 11 chunk @300) dirapikan manual (>30 salah baca meski tanpa tanda OCR). `D03`, `D07`, `D13` = false positive (gambar/panduan visual/halaman kosong).
- Stack terkunci: Python, `pdfplumber`, `transformers` + `sentencepiece`, embedding **`BAAI/bge-m3`**, vector store **`ChromaDB`** (`data/index/chroma_db`, wajib di `.gitignore`).
- Belum dikunci: LLM penyusun jawaban (target Pekan 13) & threshold penolakan final.

## Aturan Kerja untuk Gemini
- Selalu baca/minta `docs/HANDOFF_STATE.md` sebelum mengubah kode atau dokumentasi.
- Jawab langsung ke kode/perintah siap pakai (PowerShell Windows + `.venv`), sertakan cara verifikasi singkat, dan tandai hal yang belum terverifikasi (jangan mengarang hasil terminal/angka halaman/commit).
- Pastikan nama berkas, angka chunk, dan status regulasi tetap konsisten dengan `docs/metadata_korpus.csv`.
- Di akhir tiap milestone besar, tawarkan pembaruan ringkas `docs/HANDOFF_STATE.md` dan baris baru untuk `docs/LOG_PROMPT_AI.md`.
- Catatan lingkungan: bila ruang drive C: tipis saat unduh model `BAAI/bge-m3`, arahkan `$env:HF_HOME = "D:\hf_cache"`.