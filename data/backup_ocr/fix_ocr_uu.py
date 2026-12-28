import re
from pathlib import Path

# 1. Perbaikan typo OCR berulang (aman lintas dokumen)
WORD_FIXES = {
    # Header lembaga & penutup
    "PRESII'EN": "PRESIDEN",
    "PRESlDEN": "PRESIDEN",
    "PRESlOEN": "PRESIDEN",
    "PRESIOEN": "PRESIDEN",
    "PRESIEIEN": "PRESIDEN",
    "FRESIDEN": "PRESIDEN",
    "REPTJBLIK": "REPUBLIK",
    "REPUELIK": "REPUBLIK",
    "REPTIBLIK": "REPUBLIK",
    "REPUBUK": "REPUBLIK",
    "REPIIBLIK": "REPUBLIK",
    "INIX)NESIA": "INDONESIA",
    "INDONESI.A": "INDONESIA",
    "INDONESI,A": "INDONESIA",
    "INDONES1A": "INDONESIA",
    "INOONESIA": "INDONESIA",
    "INDONES]A": "INDONESIA",
    "INDONESlA": "INDONESIA",
    "PERWAKII,AN": "PERWAKILAN",
    "MANA.'EMEN": "MANAJEMEN",
    "TET\\ITANG": "TENTANG",
    "PEI{YELESAI,AN": "PENYELESAIAN",
    "BAB )(VI": "BAB XVI",
    "BAB xII": "BAB XII",
    "BAB xI": "BAB XI",
    "BLIK INDONESIA": "REPUBLIK INDONESIA",
    "UALIK INDONES": "REPUBLIK INDONESIA",
    "PUELIK INDONESIA": "REPUBLIK INDONESIA",
    "ELIK INDONESIA": "REPUBLIK INDONESIA",
    # Kata hukum & istilah umum yang sering salah OCR
    "1n1": "ini",
    "mempakan": "merupakan",
    "bemegara": "bernegara",
    "tercanhrm": "tercantum",
    "umllm": "umum",
    "arnan": "aman",
    "Persetqjuan": "Persetujuan",
    "persetqjuan": "persetujuan",
    "tqjuan": "tujuan",
    "tu.juan": "tujuan",
    "dipertanggungiawabkan": "dipertanggungjawabkan",
    "dipert nggungiawabkan": "dipertanggungjawabkan",
    "pertanggungiawaban": "pertanggungjawaban",
    "pertanggungiawab": "pertanggungjawaban",
    "men5rusun": "menyusun",
    "pen5rusunan": "penyusunan",
    "penJrusunan": "penyusunan",
    "penJ rsunan": "penyusunan",
    "p€nlrusunan": "penyusunan",
    "sebasaimana": "sebagaimana",
    "sslagaimana": "sebagaimana",
    "ssfagaimana": "sebagaimana",
    "s6lagaimans": "sebagaimana",
    "sslagairn4n4": "sebagaimana",
    "selagaimana": "sebagaimana",
    "sebagai6611\"": "sebagaimana",
    "dimalsud": "dimaksud",
    "dima}sud": "dimaksud",
    "dimal<sud": "dimaksud",
    "dimalsudkan": "dimaksudkan",
    "bagran": "bagian",
    "Bagran": "Bagian",
    "Brgian": "Bagian",
    "Bagan Ketma": "Bagian Kelima",
    "Bagan Kesatu": "Bagian Kesatu",
    "lagian Kedua": "Bagian Kedua",
    "Pemb\"Eiran": "Pembagian",
    "gagian": "Bagian",
    "Bqgian": "Bagian",
    "Bag'an": "Bagian",
    "WaIi": "Wali",
    "Wdi": "Wali",
    "Ihtalog": "Katalog",
    "Iktalog": "Katalog",
    "kewenangElnnya": "kewenangannya",
    "perancErngan": "perancangan",
    "peranc€rngan": "perancangan",
    "pengembErngan": "pengembangan",
    "pengurErngan": "pengurangan",
    "penggunEran": "penggunaan",
    "penggunErannya": "penggunaannya",
    "mengErncam": "mengancam",
    "progrErm": "program",
    "sasarErn": "sasaran",
    "pengawasErn": "pengawasan",
    "pengawasEln": "pengawasan",
    "perumusErn": "perumusan",
    "penerapcrn": "penerapan",
    "penerapzrn": "penerapan",
    "penerapErn": "penerapan",
    "penyusunErn": "penyusunan",
    "perencanaEln": "perencanaan",
    "orErng": "orang",
    "menggErmbarkan": "menggambarkan",
    "pemrosesErn": "pemrosesan",
    "pemrosescrn": "pemrosesan",
    "dErn": "dan",
    "secErra": "secara",
    "secElra": "secara",
    "secafa": "secara",
    "cElra": "cara",
    "y€rng": "yang",
    "kewenangan": "kewenangan",
    "identifrkasi": "identifikasi",
    "diidentifrkasi": "diidentifikasi",
    "mengidentilikasi": "mengidentifikasi",
    "klasifrkasi": "klasifikasi",
    "Klasifrkasi": "Klasifikasi",
    "diklasifrkasikan": "diklasifikasikan",
    "verifrkasi": "verifikasi",
    "Artifrsial": "Artifisial",
    "frskal": "fiskal",
    "nonliskal": "nonfiskal",
    "kriptografr": "kriptografi",
    "geogralis": "geografis",
    "sertilikat": "sertifikat",
    "signifrkan": "signifikan",
    "pemrolilan": "pemrofilan",
    "kemuta}hiran": "kemutakhiran",
    "kemutalhiran": "kemutakhiran",
    "dimutalhirkan": "dimutakhirkan",
    "mutalhir": "mutakhir",
    "dilalsanakan": "dilaksanakan",
    "melalsanalan": "melaksanakan",
    "melaksanalan": "melaksanakan",
    "menggunalan": "menggunakan",
    "mengunglapkan": "mengungkapkan",
    "melalrukan": "melakukan",
    "memalsul<an": "memalsukan",
    "perrrosesan": "pemrosesan",
    "perrnrosesan": "pemrosesan",
    "pemosesan": "pemrosesan",
    "penrosesan": "pemrosesan",
    "perrdapatan": "pendapatan",
    "pengwaluasi": "mengevaluasi",
    "pertrndang-undangan": "perundang-undangan",
    "penggu.naan": "penggunaan",
    "pembangu.nan": "pembangunan",
    "r.rntuk": "untuk",
    "maslng-masmg": "masing-masing",
    "masmg-masmg": "masing-masing",
    "antarinstsnsi": "antarinstansi",
    "antarinstan si": "antarinstansi",
    "konribusi": "kontribusi",
    "kebljakan": "kebijakan",
    "keb[jakan": "kebijakan",
    "kebiiakan": "kebijakan",
    "kine{a": "kinerja",
    "blockclnin": "blockchain",
    "wqiib": "wajib",
    "L,ain": "Lain",
    "l,ain": "Lain",
    "l,embaga": "Lembaga",
    "kmbaga": "Lembaga",
    "lemboga": "lembaga",
    "norrna": "norma",
    "nornrra": "norma",
    "sulei": "survei",
    "beralhir": "berakhir",
    "pedanjian": "perjanjian",
    "peftiga": "pertiga",
    "ke sej ahteraan": "kesejahteraan",
    "kesej a-hteraan": "kesejahteraan",
    "sssialis4si": "sosialisasi",
    "peniliaian": "penilaian",
    "akuntablitas": "akuntabilitas",
    "Sstandar": "Standar",
    "Pasal2SG": "Pasal 28G",
    "Pasal 7L": "Pasal 71",
    "Pasa1 7l": "Pasal 71",
    "PasaJ22": "Pasal 22",
    "PaseJ 72": "Pasal 72",
    "Pasd 66": "Pasal 66",
    "Pasd77": "Pasal 77",
    "Pa6al 60": "Pasal 60",
    "Pdsal 72": "Pasal 72",
    "2O22": "2022",
    "2O26": "2026",
    "L7 Oktober 2O22": "17 Oktober 2022",
    "NOMOR I83": "NOMOR 183",
    "ele&onic @mmet@ (e-ammere)": "electronic commerce (e-commerce)",
    "eledrunic dtution (edtt@lion)": "electronic education (e-education)",
    "eledronic hmlth (e-leaftfl": "electronic health (e-health)",
    "e-leaftfl": "e-health)",
    "ele&onic gouqrunent\n(egovenunent)": "electronic government (e-government)",
    "egovenunent": "e-government",
    "okegagalan": "kegagalan",
    "rnakro": "makro",
    "malro": "makro",
    "Iisik": "fisik",
    "alses": "akses",
    "alrtivitas": "aktivitas",
    "F\"ungsi": "Fungsi",
    "ketqjuh": "ketujuh",
    "peLaksanaan": "pelaksanaan",
    "daLam": "dalam",
    "ora.ng": "orang",
    "Fribadi": "Pribadi",
    "kibadi": "Pribadi",
    "tipidana": "dipidana",
    "sErn": "san",
    "sErrana": "sarana",
    "pengu.atan": "penguatan",
    "ganggu€Ln": "gangguan",
    "Data IndulC": "Data Induk",
    "sebagai6611": "sebagaimana",
    "seanritg bg desrgnl": "security by design)",
    "seanritg bg defailU": "security by default)",
    "topograff": "topografi",
    "geogralis": "geografis",
    "Ttansformasi": "Transformasi",
    "Tlansformasi": "Transformasi",
    "Digitaf": "Digital",
    "b. DDN": "b. DDN",
}

# 2. Tambalan blok terverifikasi per file (regex multiline)
PATCHES = {
    "UU_28_2026.txt": [
        (
            r"I\s*\nMengingat Pasal\s+ayat \(3\), Pasal 18, Pasal 20, Pasal 21, Pasal 28G\s*\nayat \(1\), dan Pasal 33 Undang-Undang Dasar Negara Republik\s*\nIndonesia\s*Tahun 1945;",
            "Mengingat Pasal 1 ayat (3), Pasal 18, Pasal 20, Pasal 21, Pasal 28G ayat (1), dan Pasal 33 Undang-Undang Dasar Negara Republik Indonesia Tahun 1945;",
        ),
        (
            r"16\.\s*SDI yang selanjutnya disebut\s*\nPenyelenggara adalah badan/lembaga/instansi yang\s*\njawab kepada Presiden\.",
            "16. Penyelenggara SDI yang selanjutnya disebut Penyelenggara adalah badan/lembaga/instansi yang bertanggung jawab kepada Presiden.",
        ),
        (
            r"a\.\s*DDN sebagai rujukan utama Perencanaan\s*\nnasional dan daerah;",
            "a. menghasilkan DDN sebagai rujukan utama Perencanaan Pembangunan nasional dan daerah;",
        ),
        (
            r"c\.\s*Pemerintahan Berbasis Digital yang efisien,\s*\ntransparan, dan akuntabel;",
            "c. mewujudkan Pemerintahan Berbasis Digital yang efisien, transparan, dan akuntabel;",
        ),
        (
            r"d\.\s*kesejahteraan masyarakat melalui\s*\npelayanan publik,\s*\nkemandirian, dan daya saing bangsa;",
            "d. meningkatkan kesejahteraan masyarakat melalui peningkatan pelayanan publik, pemberdayaan, kemandirian, dan daya saing bangsa;",
        ),
        (
            r"g\.\s*memperkuat In Data dan pengakuan\s*\nterhadap peran Desa/Kelurahan dalam produksi Data; dan",
            "g. memperkuat Interoperabilitas Data dan pengakuan terhadap peran Desa/Kelurahan dalam produksi Data; dan",
        ),
        (
            r"\(2\)\s*Kedaulatan Data Nasional sebagaimana dimaksud pada\s*\nayat \(1\)\s*lagian tidak terpisahkan dari\s*\npenyelenggaraan SDI\.",
            "(2) Kedaulatan Data Nasional sebagaimana dimaksud pada ayat (1) merupakan bagian tidak terpisahkan dari penyelenggaraan SDI.",
        ),
        (
            r"\(3\)\s*men(?:5r|y)usun Arsitektur SDI yang\s*\nberkoordinasi dengan Instansi Pusat terkait\.",
            "(3) Penyelenggara menyusun Arsitektur SDI yang berkoordinasi dengan Instansi Pusat terkait.",
        ),
        (
            r"\(2\)\s*Manajemen SDI sebagaimana dimaksud pada ayat \(1\)\s*\npaling sedikit meliputi:\s*\na\.\s*manajemen Data;\s*\nb\.\s*manajemen risiko; dan\s*\nc\s*\n\(3\)",
            "(2) Manajemen SDI sebagaimana dimaksud pada ayat (1) paling sedikit meliputi:\na. manajemen Data;\nb. manajemen risiko; dan\nc. manajemen perubahan.\n(3)",
        ),
        (
            r"Pasal 14\s*\nsebagaimana dimaksud dalam Pasal 10 huruf d",
            "Pasal 14\nPenghimpunan sebagaimana dimaksud dalam Pasal 10 huruf d",
        ),
        (
            r"Pasal 17\s*\nsebagaimana dimaksud dalam Pasal 10 huruf g",
            "Pasal 17\nPenggunaan dan pemanfaatan sebagaimana dimaksud dalam Pasal 10 huruf g",
        ),
        (
            r"\(3\)\s*Data prioritas nasional sebagaimana dimaksud pada\s*\nayat \(1\) dilakukan dalam rangka\s*\npemerintahan berbasis Data untuk mendukung:",
            "(3) Data prioritas nasional sebagaimana dimaksud pada ayat (1) dilakukan dalam rangka penyelenggaraan pemerintahan berbasis Data untuk mendukung:",
        ),
        (
            r"Agar setiap\s*\nor(?:Er|a)ng memerintahkan[\s\S]*?Djaman",
            """Agar setiap orang mengetahuinya, memerintahkan pengundangan
Undang-Undang ini dengan penempatannya dalam Lembaran Negara
Republik Indonesia.

Disahkan di Jakarta
pada tanggal 3 November 2026
PRESIDEN REPUBLIK INDONESIA,
ttd.
PRABOWO SUBIANTO

Diundangkan di Jakarta
pada tanggal 3 November 2026
MENTERI SEKRETARIS NEGARA
REPUBLIK INDONESIA,
ttd.
PRASETYO HADI

LEMBARAN NEGARA REPUBLIK INDONESIA TAHUN 2026 NOMOR 183

Salinan sesuai dengan aslinya
KEMENTERIAN SEKRETARIAT NEGARA
REPUBLIK INDONESIA
Deputi Bidang Perundang-undangan dan Administrasi Hukum,
Lydia Silvanna Djaman""",
        ),
    ],
    "UU_27_2022.txt": [
        (
            r"Pasal 3\s*\nUndang-Undang ini berasaskan\s*:\s*\na\.\s*\nb\.\s*\nkepastian hukum;",
            "Pasal 3\nUndang-Undang ini berasaskan:\na. pelindungan;\nb. kepastian hukum;",
        ),
        (
            r"b\.\s*jenis kelamin;\s*\nc\.\s*\nd\.\s*agama;",
            "b. jenis kelamin;\nc. kewarganegaraan;\nd. agama;",
        ),
        (
            r"e\.\s*rincian mengenai Informasi yang\s*\nf\.\s*jangka waktu pemrosesan Data Pribadi; dan",
            "e. rincian mengenai Informasi yang dikumpulkan;\nf. jangka waktu pemrosesan Data Pribadi; dan",
        ),
        (
            r"Pasal 26\s*\n\(1\)\s*Pemrosesan Data Pribadi disabilitas\s*\n'\s*\ndiselenggarakan secara khusus\.",
            "Pasal 26\n(1) Pemrosesan Data Pribadi penyandang disabilitas diselenggarakan secara khusus.",
        ),
        (
            r"\(3\)\s*Setiap Orang dilarang secara melawan hukum\s*\nData Pribadi yang bukan miliknya\.",
            "(3) Setiap Orang dilarang secara melawan hukum menggunakan Data Pribadi yang bukan miliknya.",
        ),
        (
            r"memalsu(?:l<|k)an Data Pribadi dengan maksud\s*(?:r\.r|u)ntuk\s*\ndiri sendiri atau orang lain yang dapat",
            "memalsukan Data Pribadi dengan maksud untuk menguntungkan diri sendiri atau orang lain yang dapat",
        ),
        (
            r"Undang-Undang ini mulai berlaku pada tanggal\s*\nAgar",
            "Undang-Undang ini mulai berlaku pada tanggal diundangkan.\nAgar",
        ),
        (
            r"Agar setiap orang mengetahuinya, memerintahkan[\s\S]*?Djaman",
            """Agar setiap orang mengetahuinya, memerintahkan pengundangan
Undang-Undang ini dengan penempatannya dalam Lembaran Negara
Republik Indonesia.

Disahkan di Jakarta
pada tanggal 17 Oktober 2022
PRESIDEN REPUBLIK INDONESIA,
ttd.
JOKO WIDODO

Diundangkan di Jakarta
pada tanggal 17 Oktober 2022
MENTERI SEKRETARIS NEGARA
REPUBLIK INDONESIA,
ttd.
PRATIKNO

LEMBARAN NEGARA REPUBLIK INDONESIA TAHUN 2022 NOMOR 196

Salinan sesuai dengan aslinya
KEMENTERIAN SEKRETARIAT NEGARA
REPUBLIK INDONESIA
Deputi Bidang Perundang-undangan dan Administrasi Hukum,
Lydia Silvanna Djaman""",
        ),
    ],
}

WATERMARK_LINE_RE = re.compile(
    r"^\s*(?:SK\s*No\s*[\dA-Za-z.,\s]+|.*(?:rf:TT|EtrEtr|trtrItr|I-fl\s*rf|tit=izr|iI=iZTF|EI\{\{rf|R=ETIJ|EEtrEtr|RE;TTi\]|rltl:-Ilt|t-l-\{lrf|kl=iEIl|TI\{f\s*rf|a:irf\s*rf|TINIiT\.TI|ii\{\s*=EIr|li\]-\{Irf|tJ\s*=i:It|i-\|-d\{rf|E1=i:IIIT|Rl-\{Irf|FtrDtrET|FtrElttr|TlIilIII|EI\{Irf|il=llrf).*)\s*$"
)

def fix_pasal_number(match: re.Match) -> str:
    raw = match.group(1)
    fixed = raw.translate(str.maketrans({"O": "0", "o": "0", "l": "1", "I": "1"}))
    return f"Pasal {fixed}"

def clean_text(filename: str, text: str) -> tuple[str, int, list[str]]:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    changes = 0

    # Hapus baris watermark / nomor SK & rapikan marker halaman
    cleaned_lines = []
    for line in text.split("\n"):
        if re.match(r"^\s*=== HALAMAN \d+ ===\s*$", line):
            cleaned_lines.append(line.strip())
            continue
        if WATERMARK_LINE_RE.match(line):
            changes += 1
            continue
        # Hapus karakter nyasar tunggal khas OCR di luar list (mis. "'", "`")
        if line.strip() in {"'", "`", "...", ".", "I", "n", "o", "tN", "3", "x", "KB", "ts", "*"}:
            changes += 1
            continue
        cleaned_lines.append(line)
    text = "\n".join(cleaned_lines)

    # Normalisasi penomoran ayat yang rusak: (21 -> (2), l2l -> (2), (2t -> (2), (U -> (1)
    for pat, repl in [
        (r"\(([2-9])[1tlI](?=\s|$)", r"(\1)"),
        (r"\(1[tlI](?=\s|$)", "(1)"),
        (r"\bl([1-9])l\b", r"(\1)"),
        (r"\(U(?=\s|$)", "(1)"),
        (r"\(t\)", "(1)"),
        (r"\bPasal\s*([lI1-9][0-9lIO]*)\b", fix_pasal_number),
    ]:
        text, n = re.subn(pat, repl, text)
        changes += n

    # Dictionary typo OCR
    for bad, good in WORD_FIXES.items():
        if bad in text:
            cnt = text.count(bad)
            text = text.replace(bad, good)
            changes += cnt

    # Rapikan spasi dan koma nyasar
    text = re.sub(r"and/\s+atau", "and/atau", text)
    text = re.sub(r"dan/\s+atau", "dan/atau", text)
    text = re.sub(r"  +", " ", text)

    # Terapkan tambalan blok terverifikasi
    for pat, repl in PATCHES.get(filename, []):
        text, n = re.subn(pat, repl, text)
        changes += n

    # Rapikan baris kosong berlebih
    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"

    # Audit sisa baris yang mencurigakan (kata hilang / noise OCR tersisa)
    audit = []
    cur_page = "?"
    suspicious_re = re.compile(
        r"(,\s*,|^\s*[a-z]\.\s*$|^\s*[a-z]\s*$|kategori\s+MII|ayat\s*\(a\)|"
        r"yang\s+dan\s+|diberi\s+untuk|tan\s*,|tas\s*;|\bIn\s+Data\b|"
        r"[€£§@&]{1}|[A-Za-z][1][A-Za-z])"
    )
    for line in text.split("\n"):
        mp = re.match(r"^=== HALAMAN (\d+) ===$", line)
        if mp:
            cur_page = mp.group(1)
            continue
        if suspicious_re.search(line):
            audit.append(f"[{filename} hal. {cur_page}] {line.strip()}")

    return text, changes, audit

def main():
    all_audit = []
    for fname in ["UU_28_2026.txt", "UU_27_2022.txt"]:
        src = Path(fname)
        if not src.exists():
            print(f"[SKIP] {fname} tidak ditemukan di folder ini.")
            continue
        raw = src.read_text(encoding="utf-8", errors="replace")
        cleaned, count, audit = clean_text(fname, raw)
        out = src.with_name(f"{src.stem}_clean.txt")
        out.write_text(cleaned, encoding="utf-8", newline="\n")
        all_audit.extend(audit)
        print(f"[OK] {fname} -> {out.name} ({count} perbaikan otomatis, {len(audit)} baris ditandai audit)")

    audit_path = Path("ocr_audit_report.txt")
    audit_path.write_text("\n".join(all_audit) + "\n", encoding="utf-8", newline="\n")
    print(f"[AUDIT] Laporan disimpan ke {audit_path.name}")

if __name__ == "__main__":
    main()
