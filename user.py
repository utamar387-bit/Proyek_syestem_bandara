"""
models/user.py
==============
Mendefinisikan class User (parent) dan semua role pengguna sistem.
Menggunakan Inheritance, Encapsulation, dan Polymorphism.
"""

from datetime import datetime


class User:
    """
    Parent class untuk semua pengguna sistem bandara.
    Menyimpan data umum: nama, username, password, role.
    """

    def __init__(self, user_id: str, nama: str, username: str, password: str, role: str):
        self._user_id = user_id          # encapsulation: private attribute
        self._nama = nama
        self._username = username
        self.__password = password       # encapsulation: sangat private (name mangling)
        self._role = role
        self._logged_in = False

    # ── Properties ──────────────────────────────────────────────────
    @property
    def user_id(self):
        return self._user_id

    @property
    def nama(self):
        return self._nama

    @property
    def username(self):
        return self._username

    @property
    def role(self):
        return self._role

    @property
    def logged_in(self):
        return self._logged_in

    # ── Methods ─────────────────────────────────────────────────────
    def cek_password(self, password: str) -> bool:
        """Verifikasi password (tidak membocorkan nilai asli)."""
        return self.__password == password

    def login(self, password: str) -> bool:
        """Login pengguna; kembalikan True jika berhasil."""
        if self.cek_password(password):
            self._logged_in = True
            print(f"\n✅ Selamat datang, {self._nama}! [{self._role}]")
            return True
        print("\n❌ Username atau password salah.")
        return False

    def logout(self):
        """Logout pengguna."""
        self._logged_in = False
        print(f"\n👋 {self._nama} telah logout. Sampai jumpa!")

    def info(self) -> str:
        """Tampilkan informasi dasar pengguna."""
        return f"[{self._role}] {self._nama} ({self._username})"

    def menu(self):
        """
        Polymorphism: setiap subclass override method ini
        untuk menampilkan menu sesuai role-nya.
        """
        raise NotImplementedError("Subclass harus mengimplementasikan method menu()")

    def __str__(self):
        return self.info()


# ═══════════════════════════════════════════════════════════════════
class Admin(User):
    """
    Role Admin Sistem.
    Mewarisi User; bertanggung jawab atas manajemen penerbangan,
    tiket, harga, promo, dan laporan.
    """

    def __init__(self, user_id: str, nama: str, username: str, password: str):
        super().__init__(user_id, nama, username, password, "Admin")

    def menu(self) -> str:
        """Polymorphism: tampilkan menu khusus Admin."""
        return """
╔══════════════════════════════╗
║        MENU ADMIN            ║
╠══════════════════════════════╣
║  1.  Tambah Penerbangan      ║
║  2.  Lihat Penerbangan       ║
║  3.  Ubah Jadwal Penerbangan ║
║  4.  Hapus Penerbangan       ║
║  5.  Kelola Tiket            ║
║  6.  Kelola Harga Tiket      ║
║  7.  Kelola Promo & Discount ║
║  8.  Validasi Pembayaran     ║
║  9.  Kelola Refund           ║
║  10. Lihat Data Penumpang    ║
║  11. Cetak Laporan           ║
║  12. Logout                  ║
╚══════════════════════════════╝"""


# ═══════════════════════════════════════════════════════════════════
class PetugasCheckIn(User):
    """
    Role Petugas Check-In.
    Menangani proses check-in penumpang di konter bandara.
    """

    def __init__(self, user_id: str, nama: str, username: str, password: str,
                 nomor_konter: str = "A1"):
        super().__init__(user_id, nama, username, password, "Petugas Check-In")
        self._nomor_konter = nomor_konter

    @property
    def nomor_konter(self):
        return self._nomor_konter

    def menu(self) -> str:
        """Polymorphism: tampilkan menu khusus Petugas Check-In."""
        return f"""
╔══════════════════════════════╗
║      MENU CHECK-IN           ║
║      Konter: {self._nomor_konter:<16}║
╠══════════════════════════════╣
║  1.  Cari Penumpang          ║
║  2.  Verifikasi Tiket        ║
║  3.  Verifikasi Identitas    ║
║  4.  Konfirmasi Kursi        ║
║  5.  Input Bagasi            ║
║  6.  Check-in Penumpang      ║
║  7.  Cetak Boarding Pass     ║
║  8.  Lihat Data Check-in     ║
║  9.  Logout                  ║
╚══════════════════════════════╝"""


# ═══════════════════════════════════════════════════════════════════
class PetugasBoarding(User):
    """
    Role Petugas Boarding.
    Memverifikasi dan mengizinkan penumpang untuk boarding.
    """

    def __init__(self, user_id: str, nama: str, username: str, password: str,
                 nomor_gate: str = "G1"):
        super().__init__(user_id, nama, username, password, "Petugas Boarding")
        self._nomor_gate = nomor_gate

    @property
    def nomor_gate(self):
        return self._nomor_gate

    @nomor_gate.setter
    def nomor_gate(self, gate: str):
        self._nomor_gate = gate

    def menu(self) -> str:
        """Polymorphism: tampilkan menu khusus Petugas Boarding."""
        return f"""
╔══════════════════════════════╗
║      MENU BOARDING           ║
║      Gate: {self._nomor_gate:<18}║
╠══════════════════════════════╣
║  1.  Lihat Daftar Boarding   ║
║  2.  Scan Boarding Pass      ║
║  3.  Validasi Gate           ║
║  4.  Boarding Penumpang      ║
║  5.  Tutup Gate Boarding     ║
║  6.  Update Status Boarding  ║
║  7.  Logout                  ║
╚══════════════════════════════╝"""


# ═══════════════════════════════════════════════════════════════════
class Penumpang(User):
    """
    Role Penumpang (passenger).
    Dapat booking tiket, melihat jadwal, check-in online, dll.
    """

    def __init__(self, user_id: str, nama: str, username: str, password: str,
                 email: str = "", no_hp: str = "", no_identitas: str = ""):
        super().__init__(user_id, nama, username, password, "Penumpang")
        self._email = email
        self._no_hp = no_hp
        self._no_identitas = no_identitas          # KTP / Passport
        self._riwayat_tiket: list = []             # daftar ID tiket

    # ── Properties ──────────────────────────────────────────────────
    @property
    def email(self):
        return self._email

    @property
    def no_hp(self):
        return self._no_hp

    @property
    def no_identitas(self):
        return self._no_identitas

    @property
    def riwayat_tiket(self):
        return self._riwayat_tiket.copy()          # kembalikan salinan (encapsulation)

    def tambah_tiket(self, tiket_id: str):
        """Tambahkan tiket ke riwayat penumpang."""
        self._riwayat_tiket.append(tiket_id)

    def hapus_tiket(self, tiket_id: str):
        """Hapus tiket dari riwayat (misal: setelah refund)."""
        if tiket_id in self._riwayat_tiket:
            self._riwayat_tiket.remove(tiket_id)

    def menu(self) -> str:
        """Polymorphism: tampilkan menu khusus Penumpang."""
        return """
╔══════════════════════════════╗
║       MENU PENUMPANG         ║
╠══════════════════════════════╣
║  1.  Booking Tiket           ║
║  2.  Lihat Tiket Saya        ║
║  3.  Lihat Jadwal Penerbangan║
║  4.  Status Penerbangan      ║
║  5.  Gunakan Voucher/Promo   ║
║  6.  Riwayat Penerbangan     ║
║  7.  Cancel Tiket            ║
║  8.  Profil Saya             ║
║  9.  Logout                  ║
╚══════════════════════════════╝"""

    def profil(self) -> str:
        """Tampilkan profil lengkap penumpang."""
        return (
            f"\n{'─'*35}\n"
            f"  PROFIL PENUMPANG\n"
            f"{'─'*35}\n"
            f"  Nama        : {self._nama}\n"
            f"  Username    : {self._username}\n"
            f"  Email       : {self._email}\n"
            f"  No. HP      : {self._no_hp}\n"
            f"  No. Identitas: {self._no_identitas}\n"
            f"  Jumlah Tiket: {len(self._riwayat_tiket)}\n"
            f"{'─'*35}"
        )


# ═══════════════════════════════════════════════════════════════════
class ManagerBandara(User):
    """
    Role Manager Bandara.
    Monitoring keseluruhan sistem dan analisis data.
    """

    def __init__(self, user_id: str, nama: str, username: str, password: str):
        super().__init__(user_id, nama, username, password, "Manager Bandara")

    def menu(self) -> str:
        """Polymorphism: tampilkan menu khusus Manager."""
        return """
╔══════════════════════════════╗
║      MENU MANAGER BANDARA    ║
╠══════════════════════════════╣
║  1.  Lihat Data Penerbangan  ║
║  2.  Lihat Data Penumpang    ║
║  3.  Monitoring Tiket        ║
║  4.  Monitoring Boarding     ║
║  5.  Monitoring Refund       ║
║  6.  Analisis Pendapatan     ║
║  7.  Statistik Penerbangan   ║
║  8.  Cetak Laporan           ║
║  9.  Logout                  ║
╚══════════════════════════════╝"""