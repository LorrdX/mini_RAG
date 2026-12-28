import argparse
from pathlib import Path

import chromadb
import torch
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent.parent
CHROMA_DIR = ROOT / "data" / "index" / "chroma_db"
MODEL_NAME = "BAAI/bge-m3"


def cari(
    client: chromadb.PersistentClient,
    model: SentenceTransformer,
    pertanyaan: str,
    nama_koleksi: str,
    top_k: int,
    kategori: str | None,
    min_skor: float | None,
) -> None:
    koleksi = client.get_collection(nama_koleksi)
    vektor = model.encode([pertanyaan], normalize_embeddings=True)[0].tolist()

    kwargs = {"query_embeddings": [vektor], "n_results": top_k}
    if kategori:
        kwargs["where"] = {"kategori": kategori}

    hasil = koleksi.query(**kwargs)
    ids = hasil["ids"][0]
    docs = hasil["documents"][0]
    metas = hasil["metadatas"][0]
    dists = hasil["distances"][0]

    print(f"\n=== [{nama_koleksi}] Top-{top_k} untuk: {pertanyaan} ===")
    if not ids:
        print("Tidak ada chunk yang cocok (cek filter kategori).")
        return

    skor_tertinggi = 1.0 - dists[0]
    if min_skor is not None and skor_tertinggi < min_skor:
        print(f"[PERINGATAN] Skor tertinggi ({skor_tertinggi:.3f}) < threshold ({min_skor:.3f}) -> kandidat DITOLAK.")

    for i, (cid, doc, meta, dist) in enumerate(zip(ids, docs, metas, dists), start=1):
        skor = 1.0 - dist  # karena hnsw:space = cosine dan embedding dinormalisasi L2
        cuplikan = " ".join(doc.split())
        if len(cuplikan) > 280:
            cuplikan = cuplikan[:280] + "..."
        print(
            f"{i}. skor={skor:.4f} | [{meta['id_dok']}] {meta['nama_berkas']} "
            f"(hal. {meta['halaman_awal']}-{meta['halaman_akhir']}) | kat={meta['kategori']}"
        )
        print(f"   id={cid} | status={meta['status_berlaku']}")
        print(f"   \"{cuplikan}\"")


def main() -> None:
    parser = argparse.ArgumentParser(description="Pencarian top-k Mini-RAG (ChromaDB + BAAI/bge-m3)")
    parser.add_argument("-q", "--pertanyaan", type=str, default=None, help="Langsung cari 1 pertanyaan")
    parser.add_argument("--ukuran", choices=["300", "600", "keduanya"], default="300")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--kategori", type=str, default=None, help="Filter kategori opsional")
    parser.add_argument("--min-skor", type=float, default=None, help="Ambang uji penolakan opsional")
    parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    args = parser.parse_args()

    device = ("cuda" if torch.cuda.is_available() else "cpu") if args.device == "auto" else args.device
    model = SentenceTransformer(MODEL_NAME, device=device)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    koleksi_list = ["chunks_300", "chunks_600"] if args.ukuran == "keduanya" else [f"chunks_{args.ukuran}"]

    if args.pertanyaan:
        for nk in koleksi_list:
            cari(client, model, args.pertanyaan, nk, args.top_k, args.kategori, args.min_skor)
        return

    print("Mode interaktif siap. Ketik 'keluar' untuk berhenti.")
    while True:
        tanya = input("\nPertanyaan> ").strip()
        if not tanya or tanya.lower() in ("keluar", "exit", "q"):
            break
        for nk in koleksi_list:
            cari(client, model, tanya, nk, args.top_k, args.kategori, args.min_skor)


if __name__ == "__main__":
    main()
