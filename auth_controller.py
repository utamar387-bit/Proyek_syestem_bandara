"""
controllers/auth_controller.py
================================
Menangani proses login dan registrasi pengguna.
"""

from user import Penumpang
from helper import (
    tampil_header, tekan_enter, input_str, input_menu,
    validasi_email, validasi_no_hp, validasi_no_identitas,
    validasi_password
)
from database import Database


def buat_id_user():
    """Buat ID user baru secara unik."""
    import random, string
    return "USR-" + "".join(random.choices(string.digits, k=5))


class AuthController:
    """Mengelola autentikasi: login dan registrasi."""

    def __init__(self, db: Database):
        self._db = db
        self._user_aktif = None

    @property
    def user_aktif(self):
        return self._user_aktif

    # ── Login ────────────────────────────────────────────────────────
    def login(self) -> bool:
        """
        Proses login; kembalikan True jika berhasil.
        Set self._user_aktif ke objek user yang login.
        """
        tampil_header("LOGIN SISTEM BANDARA")
        username = input_str("Username", 3, 30)
        password = input_str("Password", 1, 50)

        user = self._db.cari_user_by_username(username)
        if user is None:
            print("\n  ❌ Username tidak ditemukan.")
            tekan_enter()
            return False

        if user.login(password):
            self._user_aktif = user
            tekan_enter()
            return True

        tekan_enter()
        return False

    # ── Logout ───────────────────────────────────────────────────────
    def logout(self):
        """Logout user aktif."""
        if self._user_aktif:
            self._user_aktif.logout()
            self._user_aktif = None
        tekan_enter()

    # ── Registrasi Penumpang ─────────────────────────────────────────
    def registrasi_penumpang(self) -> bool:
        """
        Proses registrasi akun baru untuk penumpang.
        Kembalikan True jika berhasil.
        """
        tampil_header("REGISTRASI AKUN PENUMPANG")
        print("  Isi formulir berikut untuk membuat akun baru.\n")

        # Nama lengkap
        nama = input_str("Nama Lengkap", 3, 60)

        # Username
        while True:
            username = input_str("Username (min 4 karakter)", 4, 20)
            if self._db.cari_user_by_username(username):
                print("  ⚠  Username sudah digunakan. Coba yang lain.")
            else:
                break

        # Password
        while True:
            password = input_str("Password (min 6 karakter)", 6, 50)
            ok, pesan = validasi_password(password)
            if not ok:
                print(f"  ⚠  {pesan}")
                continue
            konfirm = input_str("Konfirmasi Password", 1, 50)
            if password != konfirm:
                print("  ⚠  Password tidak cocok.")
                continue
            break

        # Email
        while True:
            email = input_str("Email", 5, 60)
            if not validasi_email(email):
                print("  ⚠  Format email tidak valid (contoh: nama@email.com)")
            else:
                break

        # No HP
        while True:
            no_hp = input_str("No. HP (diawali 08, 10-14 digit)", 10, 14)
            if not validasi_no_hp(no_hp):
                print("  ⚠  Format HP tidak valid (contoh: 081234567890)")
            else:
                break

        # No Identitas
        print("  No. Identitas: KTP (16 digit) atau Passport (6-9 karakter)")
        while True:
            no_id = input_str("No. Identitas", 6, 20).upper()
            if not validasi_no_identitas(no_id):
                print("  ⚠  Format tidak valid. KTP: 16 digit angka. Passport: 6-9 karakter.")
            else:
                break

        # Buat objek penumpang
        uid = buat_id_user()
        penumpang = Penumpang(uid, nama, username, password, email, no_hp, no_id)

        if self._db.tambah_user(penumpang):
            print(f"\n  ✅ Akun berhasil dibuat! Silakan login dengan username '{username}'.")
            tekan_enter()
            return True
        else:
            print("\n  ❌ Gagal membuat akun. Coba lagi.")
            tekan_enter()
            return False