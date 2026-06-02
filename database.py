"""
utils/database.py
=================
Database in-memory menggunakan dictionary.
Menyimpan semua data sistem bandara dan menyediakan data dummy awal.
"""

from user import Admin, PetugasCheckIn, PetugasBoarding, Penumpang, ManagerBandara
from penerbangan import Penerbangan
from tiket import Tiket, Pembayaran, BoardingPass, Refund, Promo, HARGA_DASAR


class Database:
    """
    Pusat penyimpanan data seluruh sistem.
    Semua data disimpan dalam dictionary dengan ID sebagai key.
    """

    def __init__(self):
        # ── Pengguna sistem ──────────────────────────────────────────
        self.users: dict = {}           # {user_id: User}
        self.username_map: dict = {}    # {username: user_id}

        # ── Data operasional ─────────────────────────────────────────
        self.penerbangan: dict = {}     # {flight_id: Penerbangan}
        self.tiket: dict = {}           # {tiket_id: Tiket}
        self.pembayaran: dict = {}      # {pembayaran_id: Pembayaran}
        self.boarding_pass: dict = {}   # {bp_id: BoardingPass}
        self.refund: dict = {}          # {refund_id: Refund}
        self.promo: dict = {}           # {kode: Promo}

        # ── Harga tiket (bisa diubah admin) ─────────────────────────
        self.harga_tiket: dict = HARGA_DASAR.copy()

        # Muat data awal
        self._muat_data_dummy()

    # ── User Management ──────────────────────────────────────────────
    def tambah_user(self, user) -> bool:
        """Tambah user baru. Kembalikan False jika username sudah ada."""
        if user.username in self.username_map:
            return False
        self.users[user.user_id] = user
        self.username_map[user.username] = user.user_id
        return True

    def cari_user_by_username(self, username: str):
        """Cari user berdasarkan username."""
        uid = self.username_map.get(username)
        return self.users.get(uid)

    def cari_user_by_id(self, user_id: str):
        return self.users.get(user_id)

    # ── Penerbangan Management ───────────────────────────────────────
    def tambah_penerbangan(self, penerbangan: Penerbangan) -> bool:
        if penerbangan.flight_id in self.penerbangan:
            return False
        self.penerbangan[penerbangan.flight_id] = penerbangan
        return True

    def hapus_penerbangan(self, flight_id: str) -> bool:
        if flight_id in self.penerbangan:
            del self.penerbangan[flight_id]
            return True
        return False

    def cari_penerbangan(self, flight_id: str):
        return self.penerbangan.get(flight_id)

    def cari_penerbangan_by_rute(self, asal: str, tujuan: str) -> list:
        """Cari semua penerbangan untuk rute tertentu."""
        hasil = []
        for p in self.penerbangan.values():
            if p.asal == asal.upper() and p.tujuan == tujuan.upper():
                hasil.append(p)
        return hasil

    # ── Tiket Management ─────────────────────────────────────────────
    def tambah_tiket(self, tiket: Tiket):
        self.tiket[tiket.tiket_id] = tiket

    def cari_tiket(self, tiket_id: str):
        return self.tiket.get(tiket_id)

    def tiket_by_penumpang(self, penumpang_id: str) -> list:
        """Ambil semua tiket milik satu penumpang."""
        return [t for t in self.tiket.values() if t.penumpang_id == penumpang_id]

    def tiket_by_flight(self, flight_id: str) -> list:
        """Ambil semua tiket untuk satu penerbangan."""
        return [t for t in self.tiket.values() if t.flight_id == flight_id]

    # ── Pembayaran ───────────────────────────────────────────────────
    def tambah_pembayaran(self, pembayaran: Pembayaran):
        self.pembayaran[pembayaran.pembayaran_id] = pembayaran

    def pembayaran_by_tiket(self, tiket_id: str):
        """Ambil pembayaran untuk tiket tertentu."""
        for p in self.pembayaran.values():
            if p.tiket_id == tiket_id:
                return p
        return None

    # ── Boarding Pass ────────────────────────────────────────────────
    def tambah_boarding_pass(self, bp: BoardingPass):
        self.boarding_pass[bp.bp_id] = bp

    def bp_by_tiket(self, tiket_id: str):
        """Cari boarding pass berdasarkan ID tiket."""
        for bp in self.boarding_pass.values():
            if bp.tiket_id == tiket_id:
                return bp
        return None

    # ── Refund ───────────────────────────────────────────────────────
    def tambah_refund(self, refund: Refund):
        self.refund[refund.refund_id] = refund

    # ── Promo ────────────────────────────────────────────────────────
    def tambah_promo(self, promo: Promo) -> bool:
        if promo.kode in self.promo:
            return False
        self.promo[promo.kode] = promo
        return True

    def cari_promo(self, kode: str):
        return self.promo.get(kode.upper())

    # ═══════════════════════════════════════════════════════════════
    # DATA DUMMY
    # ═══════════════════════════════════════════════════════════════
    def _muat_data_dummy(self):
        """Memuat data awal (dummy) untuk simulasi sistem."""

        # ── Staff ────────────────────────────────────────────────────
        admin = Admin("USR-ADM01", "Budi Santoso", "admin", "admin123")
        petugas_ci = PetugasCheckIn("USR-CI01", "Sari Dewi", "checkin", "checkin123", "A1")
        petugas_bd = PetugasBoarding("USR-BD01", "Andi Wijaya", "boarding", "boarding123", "G5")
        manager = ManagerBandara("USR-MGR01", "Dr. Hendra Kusuma", "manager", "manager123")

        for u in [admin, petugas_ci, petugas_bd, manager]:
            self.tambah_user(u)

        # ── Penumpang ────────────────────────────────────────────────
        penumpang_data = [
            ("USR-P001", "Ahmad Fauzi", "ahmad", "pass123", "ahmad@email.com", "08123456789", "3201010101010001"),
            ("USR-P002", "Rina Marlina", "rina", "pass123", "rina@email.com", "08987654321", "3201010202020002"),
            ("USR-P003", "Doni Setiawan", "doni", "pass123", "doni@email.com", "08111222333", "3201010303030003"),
        ]
        for uid, nama, uname, pwd, email, hp, ktp in penumpang_data:
            p = Penumpang(uid, nama, uname, pwd, email, hp, ktp)
            self.tambah_user(p)

        # ── Penerbangan ──────────────────────────────────────────────
        flights = [
            Penerbangan("GA101", "Garuda Indonesia", "CGK", "DPS",
                        "2025-12-25 08:00", "2025-12-25 09:30", "G1",
                        {"Economy": 100, "Business": 20, "First Class": 10}),
            Penerbangan("GA202", "Garuda Indonesia", "DPS", "CGK",
                        "2025-12-25 14:00", "2025-12-25 15:30", "G2",
                        {"Economy": 100, "Business": 20, "First Class": 10}),
            Penerbangan("JT305", "Lion Air", "CGK", "SUB",
                        "2025-12-25 10:00", "2025-12-25 11:15", "G3",
                        {"Economy": 180, "Business": 12, "First Class": 0}),
            Penerbangan("QG410", "Citilink", "SUB", "CGK",
                        "2025-12-26 07:00", "2025-12-26 08:15", "G4",
                        {"Economy": 160, "Business": 0, "First Class": 0}),
            Penerbangan("SJ501", "Sriwijaya Air", "CGK", "MDN",
                        "2025-12-26 09:30", "2025-12-26 11:30", "G5",
                        {"Economy": 150, "Business": 16, "First Class": 0}),
        ]
        for f in flights:
            self.tambah_penerbangan(f)

        # ── Promo ────────────────────────────────────────────────────
        promos = [
            Promo("NATAL25", "Promo Natal 2025", "HARI_BESAR", 25.0, 500_000, 50,
                  "Diskon 25% spesial Natal"),
            Promo("EARLYBIRD10", "Early Bird 10%", "EARLY_BIRD", 10.0, 0, 100,
                  "Pesan jauh hari, hemat 10%"),
            Promo("MEMBER15", "Diskon Member", "MEMBER", 15.0, 300_000, 200,
                  "Khusus member terdaftar"),
            Promo("HARGASPECIAL", "Voucher Spesial", "VOUCHER", 30.0, 1_000_000, 10,
                  "Voucher diskon eksklusif 30%"),
        ]
        for p in promos:
            self.tambah_promo(p)

        # ── Harga tiket ──────────────────────────────────────────────
        self.harga_tiket = {
            "Economy":     500_000,
            "Business":  1_500_000,
            "First Class": 3_000_000
        }

        # ── Contoh tiket & pembayaran (data awal) ────────────────────
        penumpang_ahmad = self.cari_user_by_username("ahmad")
        flight_ga101 = self.cari_penerbangan("GA101")

        if penumpang_ahmad and flight_ga101:
            t = Tiket(
                penumpang_ahmad.user_id, penumpang_ahmad.nama,
                "GA101", "E1", "Economy", self.harga_tiket["Economy"]
            )
            t.bayar()
            flight_ga101.pesan_kursi("E1", t.tiket_id)
            penumpang_ahmad.tambah_tiket(t.tiket_id)
            self.tambah_tiket(t)

            pay = Pembayaran(t.tiket_id, t.harga_bayar, "Transfer Bank")
            pay.konfirmasi()
            self.tambah_pembayaran(pay)