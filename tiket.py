"""
models/tiket.py
===============
Class Tiket, Pembayaran, BoardingPass, Refund, Promo, dan Bagasi.
"""

import random
import string
from datetime import datetime


# ── Status Tiket ─────────────────────────────────────────────────────
STATUS_TIKET = ["Pending", "Paid", "Cancelled", "Refunded"]

# ── Harga dasar per kelas (dalam Rupiah) ─────────────────────────────
HARGA_DASAR = {
    "Economy": 500_000,
    "Business": 1_500_000,
    "First Class": 3_000_000
}

# ── Bagasi gratis per kelas (kg) ─────────────────────────────────────
BAGASI_GRATIS = {
    "Economy": 20,
    "Business": 30,
    "First Class": 40
}

# ── Biaya kelebihan bagasi per kg ────────────────────────────────────
BIAYA_KELEBIHAN_BAGASI = 50_000   # Rp 50.000 per kg


def buat_id(prefix: str = "", panjang: int = 6) -> str:
    """Buat ID acak dengan prefix tertentu."""
    chars = string.ascii_uppercase + string.digits
    return prefix + "".join(random.choices(chars, k=panjang))


# ═══════════════════════════════════════════════════════════════════
class Promo:
    """
    Menyimpan data promo/voucher diskon.

    Jenis promo:
        - VOUCHER     : kode diskon khusus
        - EARLY_BIRD  : pesan jauh-jauh hari
        - HARI_BESAR  : diskon hari besar
        - MEMBER      : diskon khusus member
    """

    def __init__(self, kode: str, nama: str, jenis: str,
                 diskon_persen: float, min_harga: float = 0,
                 batas_penggunaan: int = 100, keterangan: str = ""):
        self._kode = kode.upper()
        self._nama = nama
        self._jenis = jenis
        self._diskon_persen = diskon_persen       # 0.0 – 100.0
        self._min_harga = min_harga               # harga minimum transaksi
        self._batas_penggunaan = batas_penggunaan
        self._sudah_digunakan = 0
        self._aktif = True
        self._keterangan = keterangan

    # ── Properties ──────────────────────────────────────────────────
    @property
    def kode(self):
        return self._kode

    @property
    def nama(self):
        return self._nama

    @property
    def diskon_persen(self):
        return self._diskon_persen

    @property
    def aktif(self):
        return self._aktif

    @property
    def sisa_penggunaan(self):
        return self._batas_penggunaan - self._sudah_digunakan

    # ── Methods ─────────────────────────────────────────────────────
    def hitung_diskon(self, harga_asli: float) -> float:
        """Hitung nilai diskon dalam rupiah."""
        if harga_asli < self._min_harga:
            return 0.0
        return harga_asli * (self._diskon_persen / 100)

    def gunakan(self) -> bool:
        """Tandai promo sudah digunakan. Kembalikan False jika habis."""
        if not self._aktif or self._sudah_digunakan >= self._batas_penggunaan:
            return False
        self._sudah_digunakan += 1
        return True

    def nonaktifkan(self):
        self._aktif = False

    def validasi(self, harga: float) -> tuple[bool, str]:
        """
        Validasi apakah promo dapat digunakan.
        Return (True, "") jika valid, (False, pesan_error) jika tidak.
        """
        if not self._aktif:
            return False, "Promo sudah tidak aktif."
        if self._sudah_digunakan >= self._batas_penggunaan:
            return False, "Kuota promo sudah habis."
        if harga < self._min_harga:
            return False, f"Harga minimum transaksi: Rp {self._min_harga:,.0f}"
        return True, ""

    def tampil(self) -> str:
        return (
            f"  Kode       : {self._kode}\n"
            f"  Nama       : {self._nama}\n"
            f"  Jenis      : {self._jenis}\n"
            f"  Diskon     : {self._diskon_persen}%\n"
            f"  Min. Harga : Rp {self._min_harga:,.0f}\n"
            f"  Sisa Kuota : {self.sisa_penggunaan}\n"
            f"  Status     : {'Aktif' if self._aktif else 'Nonaktif'}\n"
            f"  Keterangan : {self._keterangan}"
        )

    def to_dict(self) -> dict:
        return {
            "kode": self._kode, "nama": self._nama, "jenis": self._jenis,
            "diskon_persen": self._diskon_persen, "min_harga": self._min_harga,
            "batas_penggunaan": self._batas_penggunaan,
            "sudah_digunakan": self._sudah_digunakan, "aktif": self._aktif,
            "keterangan": self._keterangan
        }


# ═══════════════════════════════════════════════════════════════════
class Bagasi:
    """
    Merepresentasikan data bagasi penumpang.
    Menghitung biaya kelebihan bagasi secara otomatis.
    """

    def __init__(self, kelas: str, berat_aktual: float = 0.0):
        self._kelas = kelas
        self._berat_gratis = BAGASI_GRATIS.get(kelas, 20)   # kg
        self._berat_aktual = berat_aktual                    # kg
        self._biaya_tambahan = 0.0

    @property
    def berat_aktual(self):
        return self._berat_aktual

    @berat_aktual.setter
    def berat_aktual(self, berat: float):
        if berat < 0:
            raise ValueError("Berat bagasi tidak boleh negatif.")
        self._berat_aktual = berat
        self._hitung_biaya()

    @property
    def berat_gratis(self):
        return self._berat_gratis

    @property
    def biaya_tambahan(self):
        return self._biaya_tambahan

    def _hitung_biaya(self):
        """Hitung biaya kelebihan bagasi."""
        kelebihan = max(0, self._berat_aktual - self._berat_gratis)
        self._biaya_tambahan = kelebihan * BIAYA_KELEBIHAN_BAGASI

    def tampil(self) -> str:
        kelebihan = max(0, self._berat_aktual - self._berat_gratis)
        return (
            f"  Kelas          : {self._kelas}\n"
            f"  Bagasi Gratis  : {self._berat_gratis} kg\n"
            f"  Berat Aktual   : {self._berat_aktual} kg\n"
            f"  Kelebihan      : {kelebihan} kg\n"
            f"  Biaya Tambahan : Rp {self._biaya_tambahan:,.0f}"
        )


# ═══════════════════════════════════════════════════════════════════
class Tiket:
    """
    Merepresentasikan satu tiket penerbangan.

    Status: Pending → Paid → (Cancelled → Refunded)
    """

    def __init__(self, penumpang_id: str, penumpang_nama: str,
                 flight_id: str, nomor_kursi: str, kelas: str,
                 harga_dasar: float):
        self._tiket_id = buat_id("TKT-")
        self._penumpang_id = penumpang_id
        self._penumpang_nama = penumpang_nama
        self._flight_id = flight_id
        self._nomor_kursi = nomor_kursi
        self._kelas = kelas
        self._harga_dasar = harga_dasar
        self._diskon = 0.0                         # rupiah
        self._kode_promo = ""
        self._harga_bayar = harga_dasar            # setelah diskon
        self._status = "Pending"
        self._waktu_pesan = datetime.now().strftime("%Y-%m-%d %H:%M")
        self._waktu_bayar = ""
        # Status penumpang untuk tiket ini
        self._status_penumpang = "Belum Check-in"

    # ── Properties ──────────────────────────────────────────────────
    @property
    def tiket_id(self):
        return self._tiket_id

    @property
    def penumpang_id(self):
        return self._penumpang_id

    @property
    def penumpang_nama(self):
        return self._penumpang_nama

    @property
    def flight_id(self):
        return self._flight_id

    @property
    def nomor_kursi(self):
        return self._nomor_kursi

    @property
    def kelas(self):
        return self._kelas

    @property
    def harga_dasar(self):
        return self._harga_dasar

    @property
    def harga_bayar(self):
        return self._harga_bayar

    @property
    def status(self):
        return self._status

    @property
    def status_penumpang(self):
        return self._status_penumpang

    @property
    def waktu_pesan(self):
        return self._waktu_pesan

    @property
    def kode_promo(self):
        return self._kode_promo

    # ── Methods ─────────────────────────────────────────────────────
    def terapkan_promo(self, promo: Promo) -> bool:
        """Terapkan promo ke tiket. Return False jika gagal."""
        valid, pesan = promo.validasi(self._harga_dasar)
        if not valid:
            print(f"  ❌ Promo tidak valid: {pesan}")
            return False
        if not promo.gunakan():
            print("  ❌ Promo sudah habis atau tidak aktif.")
            return False
        self._diskon = promo.hitung_diskon(self._harga_dasar)
        self._kode_promo = promo.kode
        self._harga_bayar = max(0, self._harga_dasar - self._diskon)
        print(f"  ✅ Promo '{promo.kode}' berhasil! Diskon: Rp {self._diskon:,.0f}")
        return True

    def bayar(self) -> bool:
        """Tandai tiket sebagai Paid."""
        if self._status != "Pending":
            return False
        self._status = "Paid"
        self._waktu_bayar = datetime.now().strftime("%Y-%m-%d %H:%M")
        return True

    def cancel(self) -> bool:
        """
        Batalkan tiket.
        Hanya bisa jika status Paid dan penumpang belum Boarding.
        """
        if self._status != "Paid":
            return False
        if self._status_penumpang in ["Boarding", "Selesai Terbang"]:
            return False
        self._status = "Cancelled"
        return True

    def refund(self) -> float:
        """
        Proses refund. Kembalikan jumlah refund (75% dari harga bayar).
        """
        if self._status != "Cancelled":
            return 0.0
        self._status = "Refunded"
        return self._harga_bayar * 0.75

    def update_status_penumpang(self, status: str) -> bool:
        status_valid = ["Belum Check-in", "Sudah Check-in", "Boarding", "Selesai Terbang"]
        if status not in status_valid:
            return False
        self._status_penumpang = status
        return True

    def tampil_etiket(self) -> str:
        """Cetak E-Ticket ke layar."""
        return (
            f"\n{'═'*50}\n"
            f"          ✈  E-TICKET  ✈\n"
            f"{'═'*50}\n"
            f"  ID Tiket   : {self._tiket_id}\n"
            f"  Penumpang  : {self._penumpang_nama}\n"
            f"  Penerbangan: {self._flight_id}\n"
            f"  Kursi      : {self._nomor_kursi}  ({self._kelas})\n"
            f"  Harga Dasar: Rp {self._harga_dasar:>12,.0f}\n"
            f"  Diskon     : Rp {self._diskon:>12,.0f}\n"
            f"  Kode Promo : {self._kode_promo or '-'}\n"
            f"  Total Bayar: Rp {self._harga_bayar:>12,.0f}\n"
            f"  Status     : {self._status}\n"
            f"  Dipesan    : {self._waktu_pesan}\n"
            f"  Dibayar    : {self._waktu_bayar or '-'}\n"
            f"{'═'*50}"
        )

    def to_dict(self) -> dict:
        return {
            "tiket_id": self._tiket_id,
            "penumpang_id": self._penumpang_id,
            "penumpang_nama": self._penumpang_nama,
            "flight_id": self._flight_id,
            "nomor_kursi": self._nomor_kursi,
            "kelas": self._kelas,
            "harga_dasar": self._harga_dasar,
            "diskon": self._diskon,
            "kode_promo": self._kode_promo,
            "harga_bayar": self._harga_bayar,
            "status": self._status,
            "waktu_pesan": self._waktu_pesan,
            "waktu_bayar": self._waktu_bayar,
            "status_penumpang": self._status_penumpang
        }


# ═══════════════════════════════════════════════════════════════════
class Pembayaran:
    """Merepresentasikan satu transaksi pembayaran tiket."""

    METODE_VALID = ["Transfer Bank", "Kartu Kredit", "QRIS", "OVO", "GoPay", "Dana"]

    def __init__(self, tiket_id: str, jumlah: float, metode: str):
        self._pembayaran_id = buat_id("PAY-")
        self._tiket_id = tiket_id
        self._jumlah = jumlah
        self._metode = metode
        self._status = "Menunggu"               # Menunggu / Berhasil / Gagal
        self._waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @property
    def pembayaran_id(self):
        return self._pembayaran_id

    @property
    def tiket_id(self):
        return self._tiket_id

    @property
    def jumlah(self):
        return self._jumlah

    @property
    def status(self):
        return self._status

    @property
    def metode(self):
        return self._metode

    def konfirmasi(self) -> bool:
        """Admin/sistem mengkonfirmasi pembayaran."""
        if self._status == "Menunggu":
            self._status = "Berhasil"
            return True
        return False

    def tolak(self):
        """Admin menolak pembayaran."""
        self._status = "Gagal"

    def tampil(self) -> str:
        return (
            f"\n{'─'*40}\n"
            f"  DETAIL PEMBAYARAN\n"
            f"{'─'*40}\n"
            f"  ID Pembayaran : {self._pembayaran_id}\n"
            f"  ID Tiket      : {self._tiket_id}\n"
            f"  Jumlah        : Rp {self._jumlah:,.0f}\n"
            f"  Metode        : {self._metode}\n"
            f"  Status        : {self._status}\n"
            f"  Waktu         : {self._waktu}\n"
            f"{'─'*40}"
        )

    def to_dict(self) -> dict:
        return {
            "pembayaran_id": self._pembayaran_id,
            "tiket_id": self._tiket_id,
            "jumlah": self._jumlah,
            "metode": self._metode,
            "status": self._status,
            "waktu": self._waktu
        }


# ═══════════════════════════════════════════════════════════════════
class BoardingPass:
    """
    Boarding pass yang dicetak setelah check-in berhasil.
    Berisi semua informasi yang diperlukan untuk boarding.
    """

    def __init__(self, tiket: Tiket, penerbangan_info: dict, nama_penumpang: str,
                 no_identitas: str):
        self._bp_id = buat_id("BP-")
        self._tiket_id = tiket.tiket_id
        self._penumpang_nama = nama_penumpang
        self._no_identitas = no_identitas
        self._flight_id = tiket.flight_id
        self._nomor_kursi = tiket.nomor_kursi
        self._kelas = tiket.kelas
        self._gate = penerbangan_info.get("gate", "-")
        self._waktu_berangkat = penerbangan_info.get("waktu_berangkat", "-")
        self._asal = penerbangan_info.get("asal", "-")
        self._tujuan = penerbangan_info.get("tujuan", "-")
        self._status_boarding = "Menunggu"       # Menunggu / Sudah Boarding
        self._waktu_cetak = datetime.now().strftime("%Y-%m-%d %H:%M")

    @property
    def bp_id(self):
        return self._bp_id

    @property
    def tiket_id(self):
        return self._tiket_id

    @property
    def flight_id(self):
        return self._flight_id

    @property
    def nomor_kursi(self):
        return self._nomor_kursi

    @property
    def gate(self):
        return self._gate

    @property
    def status_boarding(self):
        return self._status_boarding

    def set_boarding(self):
        """Update status setelah penumpang boarding."""
        self._status_boarding = "Sudah Boarding"

    def cetak(self) -> str:
        """Cetak boarding pass ke layar."""
        return (
            f"\n{'★'*52}\n"
            f"  {'✈  BOARDING PASS  ✈':^48}\n"
            f"{'★'*52}\n"
            f"  Nama Penumpang : {self._penumpang_nama}\n"
            f"  No. Identitas  : {self._no_identitas}\n"
            f"{'─'*52}\n"
            f"  Penerbangan    : {self._flight_id}\n"
            f"  Dari           : {self._asal}\n"
            f"  Ke             : {self._tujuan}\n"
            f"  Berangkat      : {self._waktu_berangkat}\n"
            f"{'─'*52}\n"
            f"  Kelas          : {self._kelas}\n"
            f"  Kursi          : {self._nomor_kursi}\n"
            f"  Gate           : {self._gate}\n"
            f"{'─'*52}\n"
            f"  ID Boarding    : {self._bp_id}\n"
            f"  Status         : {self._status_boarding}\n"
            f"  Dicetak        : {self._waktu_cetak}\n"
            f"{'★'*52}"
        )

    def to_dict(self) -> dict:
        return {
            "bp_id": self._bp_id,
            "tiket_id": self._tiket_id,
            "penumpang_nama": self._penumpang_nama,
            "flight_id": self._flight_id,
            "nomor_kursi": self._nomor_kursi,
            "gate": self._gate,
            "waktu_berangkat": self._waktu_berangkat,
            "asal": self._asal,
            "tujuan": self._tujuan,
            "status_boarding": self._status_boarding,
            "waktu_cetak": self._waktu_cetak
        }


# ═══════════════════════════════════════════════════════════════════
class Refund:
    """Merepresentasikan satu pengajuan refund tiket."""

    def __init__(self, tiket_id: str, penumpang_nama: str, jumlah_refund: float,
                 alasan: str = "Cancel tiket oleh penumpang"):
        self._refund_id = buat_id("RFD-")
        self._tiket_id = tiket_id
        self._penumpang_nama = penumpang_nama
        self._jumlah_refund = jumlah_refund       # 75% dari harga bayar
        self._alasan = alasan
        self._status = "Diproses"                 # Diproses / Selesai / Ditolak
        self._waktu_pengajuan = datetime.now().strftime("%Y-%m-%d %H:%M")
        self._waktu_selesai = ""

    @property
    def refund_id(self):
        return self._refund_id

    @property
    def tiket_id(self):
        return self._tiket_id

    @property
    def jumlah_refund(self):
        return self._jumlah_refund

    @property
    def status(self):
        return self._status

    def selesaikan(self):
        self._status = "Selesai"
        self._waktu_selesai = datetime.now().strftime("%Y-%m-%d %H:%M")

    def tolak(self):
        self._status = "Ditolak"
        self._waktu_selesai = datetime.now().strftime("%Y-%m-%d %H:%M")

    def tampil(self) -> str:
        return (
            f"\n{'─'*40}\n"
            f"  DETAIL REFUND\n"
            f"{'─'*40}\n"
            f"  ID Refund    : {self._refund_id}\n"
            f"  ID Tiket     : {self._tiket_id}\n"
            f"  Penumpang    : {self._penumpang_nama}\n"
            f"  Jumlah Refund: Rp {self._jumlah_refund:,.0f}\n"
            f"  Alasan       : {self._alasan}\n"
            f"  Status       : {self._status}\n"
            f"  Diajukan     : {self._waktu_pengajuan}\n"
            f"  Diselesaikan : {self._waktu_selesai or '-'}\n"
            f"{'─'*40}"
        )

    def to_dict(self) -> dict:
        return {
            "refund_id": self._refund_id,
            "tiket_id": self._tiket_id,
            "penumpang_nama": self._penumpang_nama,
            "jumlah_refund": self._jumlah_refund,
            "alasan": self._alasan,
            "status": self._status,
            "waktu_pengajuan": self._waktu_pengajuan,
            "waktu_selesai": self._waktu_selesai
        }