"""Ekstraksi PDF per halaman, pembersihan dasar, dan chunking dengan overlap.

Tahap 1: python src/ingest.py ekstrak   -> teks per dokumen (untuk dicek manual)
Tahap 2: python src/ingest.py potong    -> potongan 300 dan 600 token (JSONL)
"""
import argparse
import bisect          # mencari halaman dari posisi karakter
import csv
import json
import re
import unicodedata
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent   # folder utama proyek
RAW = AKAR / "data" / "raw"
TEKS = AKAR / "data" / "processed" / "teks"
HASIL = AKAR / "data" / "processed"
METADATA = AKAR / "docs" / "metadata_korpus.csv"

# (ukuran potongan, overlap) dalam token; overlap sekitar 17%
KONFIGURASI = [(300, 50), (600, 100)]
# Hanya tokenizer yang diunduh (bukan model), dipakai untuk menghitung token
NAMA_TOKENIZER = "BAAI/bge-m3"
PENANDA = re.compile(r"^=== HALAMAN (\d+) ===$", re.MULTILINE)


def bersihkan(teks):
    """Pembersihan dasar satu halaman. Sengaja konservatif agar isi pasal tidak hilang."""
    teks = unicodedata.normalize("NFKC", teks)      # samakan karakter, mis. ligatur "fi"
    teks = teks.replace("\u00ad", "")               # buang tanda hubung tak terlihat
    # Sambung kata berhubung yang terpotong baris; tanda "-" dipertahankan
    # supaya "undang-undang" tidak menjadi "undangundang"
    teks = re.sub(r"(\w)-[ \t]*\n[ \t]*(\w)", r"\1-\2", teks)
    baris = [re.sub(r"[ \t]+", " ", b).strip() for b in teks.split("\n")]
    # Buang baris kosong dan baris nomor halaman seperti "- 5 -"
    baris = [b for b in baris if b and not re.fullmatch(r"-\s*\d+\s*-", b)]
    # Buang kata sambung di kaki halaman regulasi, mis. "b. bahwa . . ."
    while baris and re.search(r"(\.\s?){3}$", baris[-1]) and len(baris[-1]) < 60:
        baris.pop()
    return "\n".join(baris)


def ekstrak(timpa=False):
    """Tahap 1: PDF -> satu berkas .txt per dokumen dengan penanda halaman."""
    import pdfplumber
    TEKS.mkdir(parents=True, exist_ok=True)
    daftar = sorted(p for p in RAW.iterdir() if p.suffix.lower() == ".pdf")
    if not daftar:
        print("Tidak ada PDF di data/raw/")
    for pdf_path in daftar:
        keluaran = TEKS / (pdf_path.stem + ".txt")
        if keluaran.exists() and not timpa:
            print(f"LEWATI {pdf_path.name} (sudah ada, koreksi manual dijaga)")
            continue
        bagian, mencurigakan = [], []
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for nomor, halaman in enumerate(pdf.pages, start=1):
                    isi = bersihkan(halaman.extract_text() or "")
                    if len(isi) < 100:          # hampir kosong: mungkin hasil pindaian
                        mencurigakan.append(nomor)
                    bagian.append(f"=== HALAMAN {nomor} ===\n{isi}")
        except Exception as galat:              # satu PDF rusak tidak menghentikan semua
            print(f"GAGAL {pdf_path.name}: {galat}")
            continue
        keluaran.write_text("\n".join(bagian) + "\n", encoding="utf-8")
        print(f"OK {pdf_path.name}: {len(bagian)} halaman; perlu cek OCR: {mencurigakan or '-'}")


def baca_halaman(path):
    """Baca .txt hasil verifikasi menjadi daftar (nomor_halaman, isi)."""
    potong = PENANDA.split(path.read_text(encoding="utf-8"))
    # hasil split: [sebelum, "1", isi1, "2", isi2, ...]
    return [(int(potong[i]), potong[i + 1].strip()) for i in range(1, len(potong), 2)]


def potong_dokumen(halaman, tokenizer, ukuran, overlap):
    """Potong satu dokumen; potongan boleh melintasi batas halaman.

    Mengembalikan daftar (teks, halaman_awal, halaman_akhir, jumlah_token).
    """
    gabungan, awal_karakter, nomor = "", [], []
    for no, isi in halaman:
        if not isi:
            continue
        awal_karakter.append(len(gabungan))     # posisi awal tiap halaman
        nomor.append(no)
        gabungan += isi + "\n"
    if not gabungan:
        return []
    # offset = posisi (awal, akhir) tiap token di teks asli
    offset = tokenizer(gabungan, add_special_tokens=False,
                       return_offsets_mapping=True)["offset_mapping"]

    def cari_halaman(posisi):
        return nomor[bisect.bisect_right(awal_karakter, posisi) - 1]

    hasil, mulai = [], 0
    while mulai < len(offset):
        akhir = min(mulai + ukuran, len(offset))
        a, z = offset[mulai][0], offset[akhir - 1][1]
        # ambil dari teks asli (bukan decode token) agar tulisan tidak berubah
        hasil.append((gabungan[a:z].strip(), cari_halaman(a), cari_halaman(z - 1), akhir - mulai))
        if akhir == len(offset):
            break
        mulai = akhir - overlap                 # mundur sebanyak overlap
    return hasil


def baca_kategori():
    """Ambil kolom kategori dari CSV metadata, dicocokkan lewat nama berkas."""
    if not METADATA.exists():
        return {}
    with METADATA.open(encoding="utf-8-sig", newline="") as f:
        sampel = f.readline()
        f.seek(0)
        pemisah = ";" if ";" in sampel else ","     # Excel Indonesia sering memakai ";"
        return {b["nama_berkas"]: b["kategori"]
                for b in csv.DictReader(f, delimiter=pemisah) if b["nama_berkas"]}


def potong_semua(tokenizer):
    """Tahap 2: buat chunks_300.jsonl dan chunks_600.jsonl."""
    kategori = baca_kategori()
    berkas = sorted(TEKS.glob("*.txt"))
    if not berkas:
        print("Belum ada teks. Jalankan 'ekstrak' dulu.")
        return
    for ukuran, overlap in KONFIGURASI:
        tujuan = HASIL / f"chunks_{ukuran}.jsonl"
        total = 0
        with tujuan.open("w", encoding="utf-8") as f:
            for path in berkas:
                # cari nama PDF asli (ekstensi bisa .pdf atau .PDF)
                nama = next((p.name for p in RAW.glob("*")
                             if p.stem == path.stem and p.suffix.lower() == ".pdf"),
                            path.stem + ".pdf")
                if nama not in kategori:
                    print(f"PERINGATAN: {nama} belum ada di metadata_korpus.csv")
                potongan = potong_dokumen(baca_halaman(path), tokenizer, ukuran, overlap)
                for i, (teks, h1, h2, n) in enumerate(potongan):
                    data = {"id": f"{path.stem}_{ukuran}_{i:04d}", "nama_berkas": nama,
                            "halaman_awal": h1, "halaman_akhir": h2,
                            "kategori": kategori.get(nama, ""), "jumlah_token": n,
                            "teks": teks}
                    f.write(json.dumps(data, ensure_ascii=False) + "\n")
                    total += 1
        print(f"{tujuan.name}: {total} potongan dari {len(berkas)} dokumen")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("tahap", choices=["ekstrak", "potong"])
    ap.add_argument("--timpa", action="store_true", help="ekstrak ulang, menimpa koreksi manual")
    arg = ap.parse_args()
    if arg.tahap == "ekstrak":
        ekstrak(arg.timpa)
    else:
        from transformers import AutoTokenizer
        potong_semua(AutoTokenizer.from_pretrained(NAMA_TOKENIZER))
