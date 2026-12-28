# HANDOFF_STATE.md
## Posisi
Transisi Pekan 11 -> Pekan 12 (2026-12-28).
Selesai:
- Repo lokal `mini-rag/` (`D:\Tugas kuliah\SEMESTER 3\AI\mini-rag`), struktur `src/`, `data/`, `docs/`, `eval/`, serta template `docs/metadata_korpus.csv` (14 kolom).
- Korpus final 20 PDF publik (`D01`–`D20`) sudah diekstrak ke `data/processed/teks/*.txt`. Koreksi manual `D01` (`SE_Menkominfo_9_2023.txt`) aman dilewati saat batch. Ekstensi ganda `D03` (`Buku_Panduan_GenAI_PT_2024.pdf.pdf`) sudah dirapikan.
- `D17` sudah diganti dari `Perpres_39_2019.pdf` (dicabut UU 28/2026 sejak 2026-11-03) menjadi `UU_28_2026.pdf` (UU Satu Data Indonesia, berlaku 2026-11-03). Sisa file lama `Perpres_39_2019` sudah bersih.
- Chunking final dengan tokenizer asli `BAAI/bge-m3`:
  - `data/processed/chunks_300.jsonl`: 1.553 chunk, 20 dokumen, `kat_kosong: 0` (300 token / overlap 50).
  - `data/processed/chunks_600.jsonl`: 779 chunk, 20 dokumen, `kat_kosong: 0` (600 token / overlap 100).
  - Rasio 1,99x (sesuai stride 250 vs 500 token). Kontribusi `UU_28_2026.pdf`: 101 chunk (300) dan 50 chunk (600).
- Proporsi `chunks_300.jsonl`: `Stranas_KA_2020_2045.pdf` 297 (19,1%) + `Buku_Panduan_GenAI_PT_2024.pdf` 180 (11,6%) = 30,7%; top-5 dokumen (ditambah `Perpres_132_2022.pdf` 141, `Kepmen_Komdigi_117_2026.pdf` 113, `Perpres_95_2018.pdf` 108) = 839 chunk (54,0%); `UU_28_2026.pdf` 101 (6,5%); `SE_Menkominfo_9_2023.pdf` 11 (0,7%).
- Verifikasi OCR awal: `D01` (10 hal., BERLAKU sejak 2023-12-19) dirapikan manual (>30 salah baca OCR). `D03` (12 hal.), `D07` (7 hal.), dan `D13` (1 hal.) diverifikasi sebagai false positive (gambar/panduan visual/halaman kosong).
- Draf dokumentasi `docs/LOG_KONTRIBUSI.md` (Lampiran B) dan `docs/LOG_PROMPT_AI.md` (Lampiran A) Pekan 11 sudah disiapkan.
- `GEMINI.md` sudah dibuat di root `mini-rag/` sebagai konteks kerja utama pengganti Claude.


Belum selesai / menunggu konfirmasi:
- `git push -u origin main` ke `https://github.com/LorrdX/mini_RAG.git` belum terkonfirmasi berhasil (kendala terakhir: `src refspec main does not match any`).
- Kolom `jumlah_halaman`/`catatan_ocr` baris `D17` (`UU_28_2026.pdf`), total halaman final korpus (sebelumnya 1.220 hal. saat masih `Perpres_39_2019.pdf`), tanggal diundangkan `D04`, sampel acak PDF lama, dan `diverifikasi_oleh` (`D02`–`D20`).
- `src/index.py` dan `src/search.py` belum terkonfirmasi tersimpan dan dijalankan di branch `feat/retrieval-chromadb`.
- Tugas paralel anggota (Nur Amalia, Fina, Daffarel, Rizqi) dan konfirmasi arah korpus ke Pak Taryadi, M.Cs.

## Keputusan
- Kelompok: **Kelompok 1 (tentatif)**.
- Arah korpus (Pilihan 2): asisten dokumen untuk mahasiswa (20 PDF regulasi publik JDIH & pedoman AI pendidikan tinggi).
- Stack terkunci: Python; `pdfplumber`; `transformers` + `sentencepiece`; chunk `300/overlap 50` dan `600/overlap 100`; model embedding **`BAAI/bge-m3`**; vector store **`ChromaDB`** (`data/index/chroma_db`, wajib masuk `.gitignore`).
- Penggantian korpus: `D17` = **`UU_28_2026.pdf`** (regulasi dicabut `PP 5/2021`, `Permenkominfo 3/2021`, `Perpres 22/2023`, `Perpres 39/2019` tidak dipakai di korpus utama).
- Asisten coding & dokumentasi: per 2026-12-28 beralih dari Claude ke **Gemini** memakai `GEMINI.md`; `CLAUDE_PROJECT_INSTRUCTIONS.md` disimpan sebagai arsip Pekan 11 (terpisah dari pilihan LLM di dalam aplikasi Mini-RAG).
- Belum dikunci: **LLM penyusun jawaban** (target Pekan 13) dan angka threshold penolakan final (menunggu uji skor rendah di ChromaDB).

## Kode
- `src/ingest.py`: `bersihkan`, `ekstrak` (otomatis melewati `.txt` yang sudah ada agar koreksi manual `D01` aman), `baca_halaman`, `potong_dokumen`, `baca_kategori`, `potong_semua`.
- Skema chunk JSONL: `id`, `nama_berkas`, `halaman_awal`, `halaman_akhir`, `kategori`, `jumlah_token`, `teks`.
- Skema CSV (`docs/metadata_korpus.csv`): `id,nama_berkas,judul,nomor,tahun,kategori,status_berlaku,sumber_url,lisensi,tanggal_akses,jumlah_halaman,hasil_ekstraksi,catatan_ocr,diverifikasi_oleh`.
- Rencana modul retrieval Pekan 12 (draf sudah siap, belum dijalankan): `src/index.py` (bangun koleksi `chunks_300` & `chunks_600` di ChromaDB dengan `BAAI/bge-m3` L2-normalized + metadata CSV) dan `src/search.py` (CLI pencarian top-k, filter `--kategori`, perbandingan `--ukuran`, uji `--min-skor`).
- Temuan teknis (bahan Checkpoint Pekan 12 & Bab 4/5):
  1) Heuristik OCR berbasis panjang teks punya dua sisi error: false negative pada `D01` (bertanda `-`, tetapi >30 salah baca OCR: mis. `62015`->`62ols` hal. 1, `PP 5/2021`->`2027` & `BN 544`->`Ssa` hal. 5, butir `g` hilang & `f`->`0`, `19`->`L9` & blok TTD rusak hal. 10) dan false positive pada `D03` `[3,4,12,13,14,19,38,65,82,99,136,137]`, `D07` `[1,2,14,32,62,114,194]`, serta `D13` `[4]` (gambar/panduan visual/halaman kosong).
  2) `ingest.py` memotong tepat di batas token (terdapat potongan tengah kata yang masih tertutup overlap; kandidat perbaikan iterasi Pekan 12–14).
  3) Distribusi chunk timpang (`D07` + `D03` = 30,7%, sedangkan `D01` hanya 0,7%) — perlu diuji apakah `D01` tetap terambil di `top-k`.
  4) Catatan lingkungan lokal: saat tahap `potong`, `transformers` hanya memakai tokenizer sehingga peringatan `PyTorch was not found` dan `sequence length > 8192` aman. Saat `index.py`, arahkan `$env:HF_HOME = "D:\hf_cache"` bila ruang drive C: terbatas; fallback `--device cpu` bila GPU/CUDA bermasalah.

## Next step
1) Pastikan `.gitignore` memuat `.venv/`, `__pycache__/`, `*.pyc`, `*.zip`, `data/index/`. Lengkapi `jumlah_halaman`/`catatan_ocr` `D17` (`UU_28_2026.pdf`) di `docs/metadata_korpus.csv`, pastikan `docs/LOG_KONTRIBUSI.md` & `docs/LOG_PROMPT_AI.md` tersimpan, lalu selesaikan `git commit` + `git branch -M main` + `git push -u origin main` ke `https://github.com/LorrdX/mini_RAG.git` dan undang tim (Nur Amalia, Daffarel, Fina, Rizqi) sebagai Collaborators.
2) Branch `feat/retrieval-chromadb` (Umar/Daffarel): install `sentence-transformers` & `chromadb` di `.venv`, perbarui `requirements.txt`, simpan & jalankan `src/index.py` (koleksi `chunks_300` & `chunks_600`), lalu uji `src/search.py` (cek bias `D01` + 1 pertanyaan luar korpus) dan simpan bukti output ke `eval/hasil_demo_pekan12.txt`.
3) Kerja paralel tim:
   - Nur Amalia: cek tgl diundangkan halaman akhir `D04`, cek sampel OCR PDF lama (`UU_11_2008`, `UU_14_2008`, `PP_61_2010`, `UU_12_2012`, `UU_19_2016`), lengkapi `diverifikasi_oleh` (`D02`–`D20`, termasuk `D17`).
   - Fina: buat `eval/soal_uji.csv` (25 terjawab seimbang dokumen pendek & panjang + 5 tidak ada di dokumen); dahulukan 5 soal prioritas untuk demo Checkpoint Pekan 12.
   - Rizqi: buat `docs/format_sitasi.md` (format wajib `[ID_DOK] nama_berkas (hal. X–Y)`, aturan penolakan skor rendah, dan peringatan dokumen `DIUBAH` seperti `D08`/`D09`).
4) Target Checkpoint Pekan 12 (presentasi 3 menit, bobot 4%): korpus 20 PDF (1.553 / 779 chunk) + demo pencarian `top-k` 5 pertanyaan (siapkan screenshot cadangan) + 1 tantangan teknis (dua sisi error OCR & ketimpangan chunk) + rencana sampai UAS.
5) Penutup Pekan 12: kunci LLM penyusun jawaban untuk Pekan 13, perbarui `HANDOFF_STATE.md`, `GEMINI.md`, `LOG_KONTRIBUSI.md`, dan `LOG_PROMPT_AI.md` (sertakan commit hash terbaru).