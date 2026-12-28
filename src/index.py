import argparse
import csv
import json
from pathlib import Path

import chromadb
import torch
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent.parent
DATA_PROCESSED = ROOT / "data" / "processed"
METADATA_CSV = ROOT / "docs" / "metadata_korpus.csv"
CHROMA_DIR = ROOT / "data" / "index" / "chroma_db"
MODEL_NAME = "BAAI/bge-m3"


def baca_metadata_csv(path: Path) -> dict[str, dict[str, str]]:
    hasil = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            nama = (row.get("nama_berkas") or "").strip()
            if nama:
                hasil[nama] = {
                    "id_dok": (row.get("id") or "").strip(),
                    "tahun": (row.get("tahun") or "").strip(),
                    "status_berlaku": (row.get("status_berlaku") or "").strip(),
                }
    return hasil


def baca_chunks(path: Path) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {path}")
    baris = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                baris.append(json.loads(line))
    return baris


def indeks_koleksi(
    client: chromadb.PersistentClient,
    model: SentenceTransformer,
    nama_koleksi: str,
    jsonl_path: Path,
    meta_csv: dict[str, dict[str, str]],
    batch_size_encode: int,
    batch_size_add: int = 100,
) -> None:
    chunks = baca_chunks(jsonl_path)
    print(f"\n[{nama_koleksi}] Memuat {len(chunks)} chunk dari {jsonl_path.name}")

    # Hapus koleksi lama agar tidak ada sisa dokumen yang sudah diganti (mis. Perpres 39/2019)
    try:
        client.delete_collection(nama_koleksi)
    except Exception:
        pass

    koleksi = client.create_collection(
        name=nama_koleksi,
        metadata={"hnsw:space": "cosine"},
    )

    teks_list = [c["teks"] for c in chunks]
    vektor = model.encode(
        teks_list,
        batch_size=batch_size_encode,
        normalize_embeddings=True,
        show_progress_bar=True,
    )

    for start in range(0, len(chunks), batch_size_add):
        end = start + batch_size_add
        batch_chunks = chunks[start:end]
        ids = [str(c["id"]) for c in batch_chunks]
        docs = [c["teks"] for c in batch_chunks]
        embs = vektor[start:end].tolist()
        metas = []
        for c in batch_chunks:
            extra = meta_csv.get(c["nama_berkas"], {})
            metas.append(
                {
                    "id_dok": str(extra.get("id_dok", "")),
                    "nama_berkas": str(c.get("nama_berkas", "")),
                    "halaman_awal": int(c.get("halaman_awal", 0) or 0),
                    "halaman_akhir": int(c.get("halaman_akhir", 0) or 0),
                    "kategori": str(c.get("kategori", "")),
                    "jumlah_token": int(c.get("jumlah_token", 0) or 0),
                    "tahun": str(extra.get("tahun", "")),
                    "status_berlaku": str(extra.get("status_berlaku", "")),
                }
            )
        koleksi.add(ids=ids, documents=docs, embeddings=embs, metadatas=metas)

    print(f"[{nama_koleksi}] Selesai! Total tersimpan: {koleksi.count()} chunk.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Bangun indeks ChromaDB dengan BAAI/bge-m3")
    parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--ukuran", choices=["300", "600", "keduanya"], default="keduanya")
    args = parser.parse_args()

    device = ("cuda" if torch.cuda.is_available() else "cpu") if args.device == "auto" else args.device
    print(f"Memuat model {MODEL_NAME} di device: {device}")

    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    meta_csv = baca_metadata_csv(METADATA_CSV)
    model = SentenceTransformer(MODEL_NAME, device=device)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    target = []
    if args.ukuran in ("300", "keduanya"):
        target.append(("chunks_300", DATA_PROCESSED / "chunks_300.jsonl"))
    if args.ukuran in ("600", "keduanya"):
        target.append(("chunks_600", DATA_PROCESSED / "chunks_600.jsonl"))

    for nama_koleksi, path in target:
        indeks_koleksi(client, model, nama_koleksi, path, meta_csv, args.batch_size)


if __name__ == "__main__":
    main()
