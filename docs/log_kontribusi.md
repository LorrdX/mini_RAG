# Log Kontribusi Tim — Proyek 12 Mini-RAG (Lampiran B)

## Pekan 11 (s.d. 28 Desember 2026)

| Pekan | Nama Anggota | Tugas | Bukti Berkas / Commit | Jam Kerja | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 11 | Umar Achmad Nahdi | Setup repo `mini-rag/`, uji end-to-end `src/ingest.py` (`D01` `SE_Menkominfo_9_2023.pdf` dengan tokenizer `BAAI/bge-m3`), audit & perbaikan manual >30 salah baca OCR `D01`, audit hasil chunking `D01`, unduh/kurasi & ekstraksi batch 20 PDF (`D01`–`D20`, 1.220 hal.), verifikasi non-teks `D03`/`D07`/`D13`, perbaiki ekstensi ganda `D03`, jalankan chunking batch (`chunks_300.jsonl`: 1.482 chunk; `chunks_600.jsonl`: 744 chunk; `kat_kosong: 0`), lengkapi `docs/metadata_korpus.csv`, susun `docs/HANDOFF_STATE.md`, siapkan `git init` & dokumentasi Lampiran A/B. | `src/ingest.py`, `data/processed/teks/*.txt`, `data/processed/chunks_300.jsonl`, `data/processed/chunks_600.jsonl`, `docs/metadata_korpus.csv`, `docs/HANDOFF_STATE.md` (commit menunggu push) | Sesuaikan | Selesai (sisa `git push`) |
| 11 | Nur Amalia | Cek sampel PDF lama & lengkapi `diverifikasi_oleh` pada `D02`–`D20` (plus cek tanggal diundangkan `D04`). | Menunggu laporan | Menunggu laporan | Berjalan |
| 11 | Fina | Menyusun 30 soal uji di `eval/` (25 terjawab + 5 tidak ada di dokumen) beserta kunci & halaman sumber. | Menunggu laporan | Menunggu laporan | Belum dimulai |
| 11 | Daffarel | Menyiapkan kerangka skrip embedding, pilihan indeks vektor (`FAISS`/`ChromaDB`), dan pencarian dasar `top-k`. | Menunggu laporan | Menunggu laporan | Belum dimulai |
| 11 | Rizqi | Merancang draf format jawaban bersitasi (dokumen + halaman) dan aturan penolakan skor rendah. | Menunggu laporan | Menunggu laporan | Belum dimulai |
| 12 | Umar | Implementasi `src/index.py` & `src/search.py` (`BAAI/bge-m3` + ChromaDB), pembersihan OCR otomatis `UU_28_2026.txt` (952 fix) & `UU_27_2022.txt` (486 fix), potong ulang (`1.545`/`777` chunk), serta uji awal retrieval & threshold `0.55` | `src/index.py`, `src/search.py`, `data/processed/chunks_300.jsonl`, `data/processed/chunks_600.jsonl`, `docs/HANDOFF_STATE.md` | (isi jam kerja) |
