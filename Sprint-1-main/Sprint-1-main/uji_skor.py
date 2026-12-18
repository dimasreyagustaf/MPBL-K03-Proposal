"""
uji_skor.py -- pengujian modul skor_risiko.py (tanpa library tambahan).
Jalankan:  python3 uji_skor.py
"""
from skor_risiko import hitung_skor, kategori, nilai_keputusan

jumlah = 0


def cek(nama, hasil, harapan):
    """Bandingkan hasil dengan harapan, cetak LULUS/GAGAL."""
    global jumlah
    jumlah += 1
    status = "LULUS" if hasil == harapan else "GAGAL"
    print(status, "|", nama, "| hasil =", hasil, "| harapan =", harapan)
    if hasil != harapan:
        raise SystemExit(1)


def harus_error(nama, fungsi):
    """Pastikan fungsi melempar ValueError untuk data salah."""
    global jumlah
    jumlah += 1
    try:
        fungsi()
    except ValueError as e:
        print("LULUS |", nama, "| ValueError:", e)
        return
    print("GAGAL |", nama, "| seharusnya ValueError")
    raise SystemExit(1)


def sk(os_, hari, app):
    return {"os": os_, "hari_tunda": hari, "app": app, "internet": "Stabil"}


print("== 3 skenario dari proposal ==")
cek("Aman",   (hitung_skor(sk("Ubuntu 24.04 Latest", "7", "Semua Sudah Update"))["skor"],
               hitung_skor(sk("Ubuntu 24.04 Latest", "7", "Semua Sudah Update"))["kategori"]), (0, "RENDAH"))
cek("Sedang", (hitung_skor(sk("Windows 10 Old", "30", "Browser"))["skor"],
               hitung_skor(sk("Windows 10 Old", "30", "Browser"))["kategori"]), (50, "SEDANG"))
cek("Kritis", (hitung_skor(sk("Windows 10 Old", "180", "Antivirus"))["skor"],
               hitung_skor(sk("Windows 10 Old", "180", "Antivirus"))["kategori"]), (95, "KRITIS"))

print("== Batas hari (> 90) ==")
cek("90 hari tidak dihitung", hitung_skor(sk("Windows 11 Latest", "90", "Semua Sudah Update"))["skor"], 0)
cek("91 hari dihitung",       hitung_skor(sk("Windows 11 Latest", "91", "Semua Sudah Update"))["skor"], 40)

print("== Batas kategori ==")
for skor, harapan in [(0, "RENDAH"), (30, "RENDAH"), (31, "SEDANG"), (60, "SEDANG"),
                      (61, "TINGGI"), (80, "TINGGI"), (81, "KRITIS"), (100, "KRITIS")]:
    cek("kategori(" + str(skor) + ")", kategori(skor), harapan)

print("== Batas skor maksimum 100 ==")
h = hitung_skor(sk("Windows 10 Old", "180", "Browser;Antivirus"))   # 30+40+20+25 = 115
cek("skor dibatasi 100", h["skor"], 100)
cek("rincian tetap lengkap (4 faktor)", len(h["rincian"]), 4)

print("== Rincian alasan ==")
cek("rincian skenario kritis", [p for _, p in hitung_skor(sk("Windows 10 Old", "180", "Antivirus"))["rincian"]],
    [40, 30, 25])

print("== Nilai keputusan ==")
cek("tunda saat RENDAH", nilai_keputusan("RENDAH", "tunda")[0], "WAJAR")
cek("tunda saat KRITIS", nilai_keputusan("KRITIS", "tunda")[0], "BERISIKO")
cek("update saat SEDANG", nilai_keputusan("SEDANG", "update")[0], "TEPAT")
cek("update saat TINGGI", nilai_keputusan("TINGGI", "update")[0], "BAIK")
cek("backup_update", nilai_keputusan("KRITIS", "backup_update")[0], "TEPAT")

print("== Data salah harus ditolak ==")
harus_error("hari bukan angka", lambda: hitung_skor(sk("Windows 10 Old", "abc", "Browser")))
harus_error("hari negatif",     lambda: hitung_skor(sk("Windows 10 Old", "-5", "Browser")))
harus_error("aplikasi salah ketik", lambda: hitung_skor(sk("Windows 10 Old", "10", "Brouser")))
harus_error("keputusan tidak dikenal", lambda: nilai_keputusan("RENDAH", "abaikan"))

print()
print("SEMUA", jumlah, "PENGUJIAN LULUS")
