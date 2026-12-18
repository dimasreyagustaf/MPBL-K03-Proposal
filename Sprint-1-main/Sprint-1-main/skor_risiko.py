"""
skor_risiko.py -- Bagian ALGORITMA SKOR, proyek "Update or Risk" (kelompok RISKLESS)
RKS101 Mini PBL Sprint 1.

Isi modul ini (3 fungsi):
    hitung_skor(skenario)          -> menghitung skor risiko + alasan tiap poin
    kategori(skor)                 -> mengubah skor jadi RENDAH/SEDANG/TINGGI/KRITIS
    nilai_keputusan(kat, keputusan)-> menilai keputusan pengguna (update/backup/tunda)

Cara pakai dari main.py milik teman (integrator):
    from skor_risiko import hitung_skor, nilai_keputusan
    hasil = hitung_skor(sk)                  # sk = satu baris dari skenario.csv (dict)
    status, alasan = nilai_keputusan(hasil["kategori"], "tunda")

Satu skenario (sk) adalah dict dengan kunci:
    "os"         : "Windows 10 Old" | "Windows 11 Latest" | "Ubuntu 22.04 Old" | "Ubuntu 24.04 Latest"
    "hari_tunda" : jumlah hari sejak update terakhir (teks atau angka, mis. "180")
    "app"        : "Browser" | "Office" | "Antivirus" | "Semua Sudah Update"
                   (boleh lebih dari satu, dipisah titik koma: "Browser;Antivirus")
    "internet"   : "Stabil" | "Tidak Stabil"  (TIDAK menambah skor; dipakai untuk saran)
"""

# ---------------------------------------------------------------------------
# ATURAN SKOR -- semua angka ada di sini supaya mudah dijelaskan dan diubah.
# Sumber: bagian "Proses" di proposal (Rule-Based Scoring).
# ---------------------------------------------------------------------------
BATAS_HARI = 90          # "jika hari > 90" (tepat 90 hari belum dihitung)
POIN_HARI = 40
POIN_OS_LAMA = 30        # OS bertanda "Old"
POIN_APP = {             # poin per aplikasi yang BELUM di-update
    "Browser": 20,       # rawan phishing / eksploit web
    "Antivirus": 25,     # perlindungan malware jadi tidak mutakhir
    "Office": 10,        # CATATAN: tidak ada di proposal -> nilai usulan, sepakati dgn tim
}
SKOR_MAKS = 100          # skala 0-100 (batas atas)

# Ambang kategori: (batas atas, nama). Di atas 80 = KRITIS.
# CATATAN: proposal menulis 61-100 = TINGGI tetapi juga menyebut KRITIS; ambang 81 adalah usulan.
AMBANG = [(30, "RENDAH"), (60, "SEDANG"), (80, "TINGGI")]
KATEGORI_TERTINGGI = "KRITIS"

KEPUTUSAN_VALID = ("update", "backup_update", "tunda")


def kategori(skor):
    """Ubah skor (0-100) menjadi nama kategori.

    0-30 RENDAH | 31-60 SEDANG | 61-80 TINGGI | 81-100 KRITIS
    """
    for batas, nama in AMBANG:
        if skor <= batas:
            return nama
    return KATEGORI_TERTINGGI


def hitung_skor(skenario):
    """Hitung skor risiko satu skenario dengan aturan rule-based.

    Return dict:
        {"skor": int 0-100,
         "kategori": str,
         "rincian": [(alasan, poin), ...]}   <- bahan "ALASAN" untuk feedback
    Raise ValueError bila data skenario tidak valid (mis. salah ketik di CSV).
    """
    skor = 0
    rincian = []

    # Aturan 1: update terakhir terlalu lama
    try:
        hari = int(skenario["hari_tunda"])
    except (ValueError, TypeError):
        raise ValueError("hari_tunda harus angka, bukan: " + repr(skenario.get("hari_tunda")))
    if hari < 0:
        raise ValueError("hari_tunda tidak boleh negatif: " + str(hari))
    if hari > BATAS_HARI:
        skor += POIN_HARI
        rincian.append(("Update terakhir " + str(hari) + " hari lalu (lebih dari "
                        + str(BATAS_HARI) + " hari)", POIN_HARI))

    # Aturan 2: sistem operasi versi lama
    os_nama = skenario["os"].strip()
    if os_nama.endswith("Old"):
        skor += POIN_OS_LAMA
        rincian.append(("Sistem operasi versi lama (" + os_nama + ")", POIN_OS_LAMA))

    # Aturan 3: aplikasi yang belum di-update (boleh lebih dari satu)
    for app in skenario["app"].split(";"):
        app = app.strip()
        if app == "Semua Sudah Update":
            continue                       # 0 poin
        if app not in POIN_APP:
            raise ValueError("jenis aplikasi tidak dikenal: " + repr(app))
        skor += POIN_APP[app]
        rincian.append((app + " belum di-update", POIN_APP[app]))

    # Jaga skala 0-100 (kombinasi banyak faktor bisa melebihi 100)
    skor = min(skor, SKOR_MAKS)

    return {"skor": skor, "kategori": kategori(skor), "rincian": rincian}


def nilai_keputusan(kat, keputusan):
    """Nilai keputusan pengguna terhadap kategori risikonya.

    keputusan: "update" | "backup_update" | "tunda"
    Return (status, alasan) -> bahan feedback.
    """
    if keputusan not in KEPUTUSAN_VALID:
        raise ValueError("keputusan harus salah satu dari " + str(KEPUTUSAN_VALID))

    if keputusan == "tunda":
        if kat == "RENDAH":
            return "WAJAR", "Risiko masih rendah, menunda sebentar masih aman."
        return "BERISIKO", ("Risiko " + kat + ": menunda update memberi waktu bagi "
                            "penyerang memakai celah yang sudah diketahui.")

    if keputusan == "backup_update":
        return "TEPAT", ("Backup dulu lalu update: data aman bila update gagal "
                         "atau terkena ransomware.")

    # keputusan == "update"
    if kat in ("TINGGI", "KRITIS"):
        return "BAIK", "Update segera adalah langkah benar; lebih aman lagi bila backup dulu."
    return "TEPAT", "Update menutup celah keamanan sebelum dimanfaatkan penyerang."


if __name__ == "__main__":
    # Demo mandiri: 3 skenario dari Rencana Pengujian proposal.
    demo = [
        {"os": "Ubuntu 24.04 Latest", "hari_tunda": "7",   "app": "Semua Sudah Update", "internet": "Stabil"},
        {"os": "Windows 10 Old",      "hari_tunda": "30",  "app": "Browser",            "internet": "Stabil"},
        {"os": "Windows 10 Old",      "hari_tunda": "180", "app": "Antivirus",          "internet": "Tidak Stabil"},
    ]
    for nomor, sk in enumerate(demo, start=1):
        h = hitung_skor(sk)
        print("Skenario", nomor, "|", sk["os"], "|", sk["hari_tunda"], "hari |", sk["app"])
        print("  Skor     :", h["skor"], "-", h["kategori"])
        for alasan, poin in h["rincian"]:
            print("  Alasan   : +" + str(poin), alasan)
        status, ket = nilai_keputusan(h["kategori"], "tunda")
        print("  Jika tunda:", status, "-", ket)
        print()
