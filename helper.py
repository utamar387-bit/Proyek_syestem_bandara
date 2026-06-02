"""
utils/helper.py
===============
Fungsi-fungsi bantuan: validasi input, formatting, dan tampilan.
"""

import os
import re
from datetime import datetime


def bersihkan_layar():
    """Bersihkan terminal (cross-platform)."""
    os.system("cls" if os.name == "nt" else "clear")


def tampil_header(judul: str, lebar: int = 52):
    """Cetak header dengan border."""
    print(f"\n{'═'*lebar}")
    print(f"  ✈  {judul.upper()}")
    print(f"{'═'*lebar}")


def tampil_garis(lebar: int = 52):
    print(f"{'─'*lebar}")


def tekan_enter():
    """Pause; tunggu user menekan Enter."""
    input("\n  [Tekan Enter untuk melanjutkan...]")


def format_rupiah(jumlah: float) -> str:
    """Format angka menjadi format Rupiah."""
    return f"Rp {jumlah:,.0f}"


# ── Validasi Input ───────────────────────────────────────────────────

def input_str(prompt: str, min_len: int = 1, max_len: int = 100,
              boleh_kosong: bool = False) -> str:
    """
    Input string dengan validasi panjang.
    Loop sampai input valid.
    """
    while True:
        nilai = input(f"  {prompt}: ").strip()
        if boleh_kosong and nilai == "":
            return nilai
        if len(nilai) < min_len:
            print(f"  ⚠  Minimal {min_len} karakter.")
            continue
        if len(nilai) > max_len:
            print(f"  ⚠  Maksimal {max_len} karakter.")
            continue
        return nilai


def input_angka(prompt: str, min_val: float = 0, max_val: float = float("inf"),
                bulat: bool = True) -> float:
    """
    Input angka dengan validasi rentang.
    Jika bulat=True, kembalikan int.
    """
    while True:
        try:
            nilai = float(input(f"  {prompt}: ").strip())
            if nilai < min_val or nilai > max_val:
                print(f"  ⚠  Masukkan angka antara {min_val} dan {max_val}.")
                continue
            return int(nilai) if bulat else nilai
        except ValueError:
            print("  ⚠  Harap masukkan angka yang valid.")


def input_menu(prompt: str, pilihan_valid: list) -> str:
    """
    Input pilihan menu; loop sampai input ada di pilihan_valid.
    pilihan_valid berisi string (misal: ["1","2","3","4"]).
    """
    while True:
        val = input(f"\n  {prompt}: ").strip()
        if val in pilihan_valid:
            return val
        print(f"  ⚠  Pilihan tidak valid. Pilih: {', '.join(pilihan_valid)}")


def input_ya_tidak(prompt: str) -> bool:
    """Input y/n; kembalikan True jika 'y'."""
    while True:
        val = input(f"  {prompt} (y/n): ").strip().lower()
        if val in ["y", "ya", "yes"]:
            return True
        if val in ["n", "tidak", "no"]:
            return False
        print("  ⚠  Ketik 'y' untuk ya atau 'n' untuk tidak.")


def validasi_email(email: str) -> bool:
    """Validasi format email sederhana."""
    pola = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pola, email))


def validasi_no_hp(no_hp: str) -> bool:
    """Validasi nomor HP: 10-14 digit, diawali 08."""
    return bool(re.match(r"^08\d{8,12}$", no_hp))


def validasi_no_identitas(no_id: str) -> bool:
    """Validasi KTP/Passport: 16 digit angka atau 6-9 karakter alfanumerik."""
    return (
        bool(re.match(r"^\d{16}$", no_id)) or          # KTP 16 digit
        bool(re.match(r"^[A-Z0-9]{6,9}$", no_id))      # Passport
    )


def validasi_datetime(dt_str: str) -> bool:
    """Validasi format datetime: YYYY-MM-DD HH:MM."""
    try:
        datetime.strptime(dt_str, "%Y-%m-%d %H:%M")
        return True
    except ValueError:
        return False


def validasi_password(password: str) -> tuple[bool, str]:
    """
    Validasi kekuatan password.
    Return (True, "") jika valid, (False, pesan) jika tidak.
    """
    if len(password) < 6:
        return False, "Password minimal 6 karakter."
    return True, ""


def pilih_dari_list(daftar: list, prompt: str = "Pilih nomor") -> any:
    """
    Tampilkan daftar bernomor dan minta user memilih.
    Kembalikan item yang dipilih, atau None jika batal.
    """
    if not daftar:
        print("  (Tidak ada pilihan tersedia)")
        return None

    for i, item in enumerate(daftar, 1):
        print(f"  {i}. {item}")
    print("  0. Batal")

    pilihan = input_angka(prompt, 0, len(daftar))
    if pilihan == 0:
        return None
    return daftar[int(pilihan) - 1]


def tabel_sederhana(header: list, baris: list, lebar_kolom: list = None):
    """
    Cetak tabel sederhana di terminal.

    Parameters:
        header      : list nama kolom
        baris       : list of list nilai
        lebar_kolom : list lebar tiap kolom (default auto 18)
    """
    if lebar_kolom is None:
        lebar_kolom = [18] * len(header)

    # Header
    baris_header = "  " + " | ".join(
        str(h)[:lw].ljust(lw) for h, lw in zip(header, lebar_kolom)
    )
    print(baris_header)
    print("  " + "-" * (sum(lebar_kolom) + 3 * (len(header) - 1)))

    # Isi
    for row in baris:
        baris_str = "  " + " | ".join(
            str(v)[:lw].ljust(lw) for v, lw in zip(row, lebar_kolom)
        )
        print(baris_str)