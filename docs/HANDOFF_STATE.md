# HANDOFF_STATE.md
## Posisi
Pekan 11 selesai (2026-12-27):
- Repo `mini-rag/` lengkap dengan 20 PDF publik (`D01`–`D20`, total 1.220 halaman) dan `docs/metadata_korpus.csv` (14 kolom).
- Ekstraksi `data/processed/teks/*.txt` selesai untuk seluruh 20 dokumen; koreksi manual `D01` (`SE_Menkominfo_9_2023.txt`) aman dilewati. Ekstensi ganda `Buku_Panduan_GenAI_PT_2024.pdf.pdf` sudah dirapikan.
- Chunking batch selesai dengan tokenizer asli `BAAI/bge-m3`:
  - `data/processed/chunks_300.jsonl`: 1.482 chunk, 20 dokumen, `kat_kosong: 0` (300 token / overlap 50).
  - `data/processed/chunks_600.jsonl`: 744 chunk, 20 dokumen, `kat_kosong: 0` (600 token / overlap 100).
  - Rasio 1,99x sesuai perbandingan stride 250 vs 500 token.
- Distribusi chunk tidak merata (`chunks_300.jsonl`): `Stranas_KA_2020_2045.pdf` 297 (20,0%) dan `Buku_Panduan_GenAI_PT_2024.pdf` 180 (12,1%) mendominasi 32,2%; top-5 dokumen (termasuk `Perpres_132_2022` 141, `Kepmen_Komdigi_117_2026` 113, `Perpres_95_2018` 108) mencapai 56,6%; jangkar `SE_Menkominfo_9_2023.pdf` hanya 11 chunk (0,7%).

## Keputusan
- Stack terkunci: Python; `pdfplumber`; `transformers` + `sentencepiece`; tokenizer `BAAI/bge-m3`; chunk `300/overlap 50` dan `600/overlap 100`.
- Arah korpus (Pilihan 2): asisten dokumen mahasiswa; 20 PDF regulasi publik & pedoman AI pendidikan tinggi. Nomor kelompok: `[nomor]` (belum diisi).
- Status regulasi penting: `D17` (`Perpres_39_2019.pdf`) berstatus `DICABUT` oleh UU 28/2026 sejak 2026-11-03 (sementara dipertahankan sebagai historis, opsi ganti ke `UU_28_2026.pdf`). Regulasi lama (`PP 5/2021`, `Permenkominfo 3/2021`, `Perpres 22/2023`) tidak dimasukkan ke korpus utama.
- Belum dikunci: model embedding final, indeks vektor (`FAISS` / `ChromaDB`), LLM penyusun jawaban.

## Kode
- `src/ingest.py`: `bersihkan`, `ekstrak` (sudah melewati file `.txt` yang ada), `baca_halaman`, `potong_dokumen`, `baca_kategori`, `potong_semua`.
- Skema chunk JSONL: `id`, `nama_berkas`, `halaman_awal`, `halaman_akhir`, `kategori`, `jumlah_token`, `teks`.
- Skema CSV (`docs/metadata_korpus.csv`): `id,nama_berkas,judul,nomor,tahun,kategori,status_berlaku,sumber_url,lisensi,tanggal_akses,jumlah_halaman,hasil_ekstraksi,catatan_ocr,diverifikasi_oleh`.
- Temuan teknis (bahan Checkpoint Pekan 12 & Bab 4/5):
  1) Heuristik OCR berbasis panjang teks punya dua sisi error: false negative pada `D01` (tidak ditandai `-`, tapi >30 salah baca OCR sudah dirapikan manual) dan false positive pada `D03` (12 hlm), `D07` (7 hlm), dan `D13` (1 hlm) yang ternyata berisi gambar/panduan visual/halaman kosong.
  2) Pemotongan masih tepat di batas token sehingga beberapa chunk mulai/berakhir di tengah kata (masih tertutup overlap; kandidat perbaikan iterasi Pekan 12–14).

## Next step
1) Rapikan sisa kecil korpus: cek tanggal diundangkan `D04` (`Permendikbudristek_39_2021.pdf`), cek sampel acak PDF lama + isi `diverifikasi_oleh` di CSV, putuskan `D17` (tetap historis atau ganti `UU_28_2026.pdf`).
2) Tambahkan `.gitignore`, catat arsip Lampiran A (log prompt + alat/versi + verifikasi) & Lampiran B (Log Kontribusi Pekan 11), lalu unggah `mini-rag/` ke GitHub/Drive tim.
3) Daffarel: kunci model embedding + indeks vektor (`FAISS`/`ChromaDB`), bangun skrip indexing & pencarian dasar `top-k` untuk demo 5 pertanyaan Checkpoint Pekan 12 (presentasi 3 menit, bobot 4%).
4) Fina: susun 30 soal uji di `eval/` (25 terjawab + 5 tidak ada di dokumen) yang seimbang antara dokumen jangkar pendek (`D01`, `D04`) dan dokumen panjang (`D02`, `D03`, `D07`), lengkap dengan kunci & sumber halaman.
5) Rizqi: rancang format jawaban bersitasi (dokumen + halaman) & aturan penolakan untuk skor kemiripan rendah.