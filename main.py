"""
main.py
=======
Program utama Sistem Bandara.
Entry point: menampilkan menu utama dan mengarahkan ke controller yang sesuai.

Cara menjalankan:
    python main.py

Akun default untuk testing:
    Admin     : admin / admin123
    Check-In  : checkin / checkin123
    Boarding  : boarding / boarding123
    Manager   : manager / manager123
    Penumpang : ahmad / pass123  |  rina / pass123  |  doni / pass123
"""

import sys
import os

# Tambahkan direktori root ke sys.path agar import berjalan
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import Database
from auth_controller import AuthController
from admin_controller import AdminController
from checkin_controller import CheckInController
from boarding_controller import BoardingController
from penumpang_controller import PenumpangController
from manager_controller import ManagerController
from helper import tampil_header, tekan_enter, input_menu, bersihkan_layar


# ══════════════════════════════════════════════════════════════════
# INISIALISASI DATABASE (singleton)
# ══════════════════════════════════════════════════════════════════
db = Database()


def tampil_selamat_datang():
    """Tampilkan banner pembuka."""
    bersihkan_layar()
    print("""
╔══════════════════════════════════════════════════════╗
║                                                      ║
║          ✈   SISTEM INFORMASI BANDARA   ✈           ║
║                                                      ║
║         Selamat Datang di Bandara Nusantara          ║
║              Sistem Manajemen Terpadu                ║
║                                                      ║
╚══════════════════════════════════════════════════════╝
""")


def menu_utama() -> str:
    """Tampilkan menu utama dan kembalikan pilihan."""
    print("""
  ┌──────────────────────────────────────┐
  │         PILIH PORTAL LOGIN           │
  ├──────────────────────────────────────┤
  │  1.  Login sebagai Admin             │
  │  2.  Login sebagai Petugas Check-In  │
  │  3.  Login sebagai Petugas Boarding  │
  │  4.  Login sebagai Manager Bandara   │
  │  5.  Login sebagai Penumpang         │
  │  6.  Registrasi Akun Penumpang       │
  │  0.  Keluar dari Sistem              │
  └──────────────────────────────────────┘""")
    return input_menu("Pilihan", ["0", "1", "2", "3", "4", "5", "6"])


def jalankan_sistem():
    """Loop utama program."""
    auth = AuthController(db)

    while True:
        tampil_selamat_datang()
        pilihan = menu_utama()

        if pilihan == "0":
            print("\n  Terima kasih telah menggunakan Sistem Bandara Nusantara.")
            print("  Selamat Terbang! ✈\n")
            sys.exit(0)

        elif pilihan == "6":
            # Registrasi penumpang baru
            auth.registrasi_penumpang()
            continue

        # Tentukan role yang diharapkan berdasarkan pilihan
        role_map = {
            "1": "Admin",
            "2": "Petugas Check-In",
            "3": "Petugas Boarding",
            "4": "Manager Bandara",
            "5": "Penumpang",
        }
        role_diharapkan = role_map[pilihan]

        # Proses login
        if not auth.login():
            continue

        user = auth.user_aktif

        # Validasi role sesuai portal yang dipilih
        if user.role != role_diharapkan:
            print(f"\n  ❌ Akun ini bukan {role_diharapkan}.")
            print(f"     Role Anda: {user.role}")
            auth._user_aktif = None
            tekan_enter()
            continue

        # Arahkan ke controller yang sesuai
        try:
            if user.role == "Admin":
                ctrl = AdminController(db, user)
                ctrl.jalankan()

            elif user.role == "Petugas Check-In":
                ctrl = CheckInController(db, user)
                ctrl.jalankan()

            elif user.role == "Petugas Boarding":
                ctrl = BoardingController(db, user)
                ctrl.jalankan()

            elif user.role == "Manager Bandara":
                ctrl = ManagerController(db, user)
                ctrl.jalankan()

            elif user.role == "Penumpang":
                ctrl = PenumpangController(db, user)
                ctrl.jalankan()

        except KeyboardInterrupt:
            print("\n\n  [Sesi dihentikan oleh pengguna]")

        finally:
            # Logout otomatis saat keluar dari menu
            auth.logout()


# ══════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    jalankan_sistem()