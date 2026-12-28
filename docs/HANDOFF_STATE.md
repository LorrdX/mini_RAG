# HANDOFF_STATE.md — Status Proyek Mini-RAG

## Status Terkini (2026-12-28 — Pekan 12)
- **Branch aktif:** hanya `main` (aturan wajib: 1 file = 1 orang).
- **Korpus:** 20 PDF aktif (D01–D20). File cadangan OCR asli & skrip audit disimpan lokal di `data/backup_ocr/` (di-ignore Git).
- **Pembersihan OCR otomatis (`fix_ocr_uu.py`):**
  - `UU_28_2026.txt` (D17): 952 perbaikan otomatis (275 baris ditandai audit, mayoritas baris huruf butir tunggal).
  - `UU_27_2022.txt` (D11): 486 perbaikan otomatis (53 baris ditandai audit).
- **Hasil chunking terbaru:** `chunks_300.jsonl` = **1.545 chunk**, `chunks_600.jsonl` = **777 chunk**.
- **Pipeline retrieval:** `src/index.py` dan `src/search.py` berjalan dengan `BAAI/bge-m3` + `ChromaDB` (`hnsw:space=cosine`).
  - *Catatan performa:* `torch` saat ini masih berjalan di `cpu` (`chunks_300` selesai dalam 16 menit 16 detik). Opsi berikutnya: pasang build PyTorch CUDA untuk GPU RTX 5050 jika perlu re-index ulang korpus.

## Hasil Uji Awal `src/search.py` (`--min-skor 0.55`)
- **In-corpus dengan nama dokumen** (`"Apa saja 9 nilai etika kecerdasan artifisial menurut SE Menkominfo 9 Tahun 2023?"`, sebelum bersih OCR):
  - `chunks_300`: #1 `0.6930` (D01)
  - `chunks_600`: #1 `0.6902` (D01)
- **In-corpus tanpa nama dokumen** (`"Apa saja 9 nilai etika kecerdasan artifisial?"`):
  - `chunks_300`: #1 `0.6717` (D01, hal. 7–9)
  - `chunks_600`: #1 `0.6691` (D07) dan #2 `0.6494` (D01, hal. 7–10)
- **Out-of-corpus jauh** (`"Berapa tarif pajak penghasilan badan UMKM tahun 2026?"`, sebelum bersih OCR):
  - `chunks_300`: #1 `0.4772`
  - `chunks_600`: #1 `0.4320`
- **Out-of-corpus menyerempet digital** (`"Berapa tarif PPN transaksi marketplace digital di Indonesia tahun 2026?"`):
  - `chunks_300`: #1 `0.4977` (**DITOLAK**)
  - `chunks_600`: #1 `0.5062` (**DITOLAK**)

## Catatan Temuan OCR untuk `docs/metadata_korpus.csv`
- **D17 (`UU_28_2026.pdf`) hal. 63–64:** blok pengesahan & pengundangan sudah dirapikan di `.txt`, perlu verifikasi tanggal diundangkan di PDF asli.
- **D11 (`UU_27_2022.pdf`) hal. 34–35:** blok salinan tanda tangan Setneg rusak OCR sebelum dibersihkan.
- **Temuan minor tambahan (dicatat saja):** D07 hal. 40–41 (urutan 2 kolom tercampur), hal. 43–45 (header menyela & `"Yang Mahas Esa"`), hal. 159–161 (kode `"3110"`); D16 hal. 66–67 (`"elisiensi"`) & hal. 104–107 (`"20t8 - 2020"`, bullet `"o"`); D19 hal. 12–13 (`"nertpandemi"`); D02 hal. 8–10 (`"a tau"`) & hal. 10–11 (`"TENTA NG"`, `"JAL UR PEND"`); D13 hal. 53–54 (`"elektonik"`).

## Tindak Lanjut Berikutnya
- Cek manual kelengkapan butir 1–9 pada chunk `SE_Menkominfo_9_2023_300_0007` s.d. `_0009`.
- **Nur Amalia:** update `catatan_ocr` di `docs/metadata_korpus.csv` untuk temuan OCR D02, D07, D11, D13, D16, D17, D19.
- **Fina:** kirim 5 soal prioritas untuk demo Checkpoint Pekan 12.
- **Rizqi:** masukkan patokan awal `0.55` ke `docs/format_sitasi.md`.
- **Daffarel:** uji 5 soal prioritas dari Fina dengan `--ukuran keduanya --min-skor 0.55` dan simpan ke `eval/hasil_demo_pekan12.txt`.