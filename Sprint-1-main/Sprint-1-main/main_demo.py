"""
main_demo.py -- DEMO alur inti Sprint 1 "Update or Risk" (RISKLESS).

PENGISI SEMENTARA: fungsi baca_skenario, minta_kode, minta_keputusan, beri_feedback,
dan catat_log di sini hanya agar alur inti bisa dijalankan dan di-screenshot.
Nanti diganti/digabung dengan versi milik anggota lain. Bagian milik Farrel
(algoritma skor) ada di skor_risiko.py.

Alur: skenario.csv -> baca_skenario() -> minta_keputusan() -> hitung_skor()
      -> beri_feedback() -> catat_log() -> hasil.csv
"""
import csv

from skor_risiko import hitung_skor, nilai_keputusan

PILIHAN = {"1": "update", "2": "backup_update", "3": "tunda"}


def baca_skenario(nama_berkas):
    try:
        with open(nama_berkas, encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except FileNotFoundError:
        print("Berkas skenario tidak ada:", nama_berkas)
        return []


def minta_kode():
    while True:
        k = input("Kode peserta (P01, P02, ...): ").strip().upper()
        if len(k) == 3 and k[0] == "P" and k[1:].isdigit():
            return k
        print("Pakai kode seperti P01, bukan nama.")


def minta_keputusan(sk):
    print()
    print(sk["id"], "|", sk["os"], "| update terakhir", sk["hari_tunda"],
          "hari lalu | belum update:", sk["app"], "| internet:", sk["internet"])
    while True:
        j = input("  1=update  2=backup lalu update  3=tunda : ").strip()
        if j in PILIHAN:
            return PILIHAN[j]
        print("  Ketik 1, 2, atau 3.")


def beri_feedback(sk, hasil, keputusan):
    status, alasan = nilai_keputusan(hasil["kategori"], keputusan)
    print("Skor risiko :", hasil["skor"], "-", hasil["kategori"])
    for teks, poin in hasil["rincian"]:
        print("Alasan      : +" + str(poin), teks)
    print("Keputusanmu :", keputusan, "->", status)
    print("Saran       :", alasan)
    if sk["internet"] == "Tidak Stabil":
        print("Catatan     : koneksi tidak stabil, unduh update saat jaringan stabil.")
    return status


def catat_log(peserta, sk, hasil, keputusan, status):
    baris = [peserta, sk["id"], str(hasil["skor"]), hasil["kategori"], keputusan, status]
    with open("hasil.csv", "a", encoding="utf-8") as f:
        f.write(",".join(baris) + "\n")


def main():
    while True:
        print("== Update or Risk ==")
        pilih = input("1) Mulai  0) Keluar  Pilih: ")
        if pilih == "1":
            daftar = baca_skenario("skenario.csv")
            print(len(daftar), "skenario dibaca")
            peserta = minta_kode()
            for sk in daftar:
                keputusan = minta_keputusan(sk)
                hasil = hitung_skor(sk)
                status = beri_feedback(sk, hasil, keputusan)
                catat_log(peserta, sk, hasil, keputusan, status)
            print()
            print("Hasil dicatat di hasil.csv")
        elif pilih == "0":
            break


main()
