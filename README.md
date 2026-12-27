# Mini-RAG Asisten Dokumen Akademik & Regulasi Publik Digital (Proyek 12)

## Struktur
    data/raw/         PDF asli (jangan diubah)
    data/processed/   teks/ (hasil ekstraksi, diverifikasi manual), chunks_300.jsonl, chunks_600.jsonl
    src/ingest.py     ekstraksi, pembersihan, chunking
    eval/             soal uji dan hasil evaluasi
    docs/             metadata korpus, log kontribusi, log prompt AI

## Cara pakai
    pip install -r requirements.txt
    python src/ingest.py ekstrak     # PDF -> data/processed/teks/*.txt
    # periksa dan koreksi .txt secara manual (bandingkan dengan PDF)
    python src/ingest.py potong      # .txt -> chunks_300.jsonl dan chunks_600.jsonl

`ekstrak` tidak menimpa .txt yang sudah ada, supaya koreksi manual aman.
Pakai `--timpa` hanya jika ingin mengulang dari PDF.
Nomor halaman = urutan halaman di berkas PDF, bukan nomor yang tercetak.
