"""
models/penerbangan.py
=====================
Class Penerbangan merepresentasikan satu jadwal penerbangan.
"""

from datetime import datetime


# Status penerbangan yang valid
STATUS_PENERBANGAN = [
    "On Schedule",
    "Delayed",
    "Boarding",
    "Departed",
    "Arrived",
    "Cancelled"
]


class Penerbangan:
    """
    Merepresentasikan satu jadwal penerbangan.

    Attributes:
        _flight_id      : ID unik penerbangan (misal: GA101)
        _maskapai       : Nama maskapai (misal: Garuda Indonesia)
        _asal           : Kota/bandara asal
        _tujuan         : Kota/bandara tujuan
        _waktu_berangkat: Waktu keberangkatan (datetime)
        _waktu_tiba     : Estimasi waktu tiba (datetime)
        _gate           : Nomor gate
        _kapasitas      : Total kursi tersedia
        _kursi_tersedia : Kursi yang belum dipesan (dict kelas -> list kursi)
        _status         : Status penerbangan
    """

    def __init__(self, flight_id: str, maskapai: str, asal: str, tujuan: str,
                 waktu_berangkat: str, waktu_tiba: str, gate: str,
                 kapasitas: dict = None):
        """
        Parameters:
            kapasitas : dict dengan key 'Economy', 'Business', 'First Class'
                        contoh: {'Economy': 100, 'Business': 20, 'First Class': 10}
        """
        self._flight_id = flight_id
        self._maskapai = maskapai
        self._asal = asal.upper()
        self._tujuan = tujuan.upper()
        self._waktu_berangkat = waktu_berangkat   # string: "2025-12-25 08:00"
        self._waktu_tiba = waktu_tiba             # string: "2025-12-25 10:30"
        self._gate = gate
        self._status = "On Schedule"

        # Default kapasitas jika tidak diberikan
        if kapasitas is None:
            kapasitas = {"Economy": 100, "Business": 20, "First Class": 10}

        self._kapasitas = kapasitas
        # Inisialisasi kursi tersedia per kelas
        self._kursi_tersedia = self._buat_kursi(kapasitas)
        # Kursi yang sudah terpesan: {nomor_kursi: tiket_id}
        self._kursi_terpesan: dict = {}

    # ── Kursi Setup ─────────────────────────────────────────────────
    def _buat_kursi(self, kapasitas: dict) -> dict:
        """Buat nomor kursi untuk setiap kelas."""
        kursi = {}
        # Economy: E1 - En
        kursi["Economy"] = [f"E{i}" for i in range(1, kapasitas.get("Economy", 100) + 1)]
        # Business: B1 - Bn
        kursi["Business"] = [f"B{i}" for i in range(1, kapasitas.get("Business", 20) + 1)]
        # First Class: F1 - Fn
        kursi["First Class"] = [f"F{i}" for i in range(1, kapasitas.get("First Class", 10) + 1)]
        return kursi

    # ── Properties ──────────────────────────────────────────────────
    @property
    def flight_id(self):
        return self._flight_id

    @property
    def maskapai(self):
        return self._maskapai

    @property
    def asal(self):
        return self._asal

    @property
    def tujuan(self):
        return self._tujuan

    @property
    def waktu_berangkat(self):
        return self._waktu_berangkat

    @waktu_berangkat.setter
    def waktu_berangkat(self, value: str):
        self._waktu_berangkat = value

    @property
    def waktu_tiba(self):
        return self._waktu_tiba

    @waktu_tiba.setter
    def waktu_tiba(self, value: str):
        self._waktu_tiba = value

    @property
    def gate(self):
        return self._gate

    @gate.setter
    def gate(self, value: str):
        self._gate = value

    @property
    def status(self):
        return self._status

    @property
    def kapasitas(self):
        return self._kapasitas.copy()

    # ── Kursi Methods ────────────────────────────────────────────────
    def get_kursi_tersedia(self, kelas: str) -> list:
        """Kembalikan daftar kursi yang masih tersedia untuk kelas tertentu."""
        semua = self._kursi_tersedia.get(kelas, [])
        return [k for k in semua if k not in self._kursi_terpesan]

    def pesan_kursi(self, nomor_kursi: str, tiket_id: str) -> bool:
        """
        Pesan kursi. Kembalikan True jika berhasil.
        Validasi: kursi tidak boleh sudah terpesan.
        """
        if nomor_kursi in self._kursi_terpesan:
            return False
        # Cek kursi valid
        for kelas, daftar in self._kursi_tersedia.items():
            if nomor_kursi in daftar:
                self._kursi_terpesan[nomor_kursi] = tiket_id
                return True
        return False

    def batalkan_kursi(self, nomor_kursi: str) -> bool:
        """Batalkan pemesanan kursi (untuk refund)."""
        if nomor_kursi in self._kursi_terpesan:
            del self._kursi_terpesan[nomor_kursi]
            return True
        return False

    def cek_kursi_tersedia(self, nomor_kursi: str) -> bool:
        """Cek apakah kursi tertentu masih tersedia."""
        return nomor_kursi not in self._kursi_terpesan

    def get_kelas_kursi(self, nomor_kursi: str) -> str:
        """Tentukan kelas berdasarkan prefix nomor kursi."""
        if nomor_kursi.startswith("F"):
            return "First Class"
        elif nomor_kursi.startswith("B"):
            return "Business"
        else:
            return "Economy"

    def total_kursi_terpesan(self) -> int:
        return len(self._kursi_terpesan)

    def total_kursi_tersedia(self) -> int:
        total = sum(len(v) for v in self._kursi_tersedia.values())
        return total - len(self._kursi_terpesan)

    # ── Status Methods ───────────────────────────────────────────────
    def update_status(self, status_baru: str) -> bool:
        """Update status penerbangan dengan validasi."""
        if status_baru in STATUS_PENERBANGAN:
            self._status = status_baru
            return True
        return False

    # ── Display ─────────────────────────────────────────────────────
    def tampil_singkat(self) -> str:
        """Tampilkan info penerbangan dalam satu baris."""
        return (
            f"  {self._flight_id:<8} | {self._maskapai:<20} | "
            f"{self._asal} → {self._tujuan:<5} | "
            f"{self._waktu_berangkat:<16} | Gate {self._gate:<4} | "
            f"{self._status}"
        )

    def tampil_detail(self) -> str:
        """Tampilkan info penerbangan secara lengkap."""
        kursi_ec = len(self.get_kursi_tersedia("Economy"))
        kursi_bc = len(self.get_kursi_tersedia("Business"))
        kursi_fc = len(self.get_kursi_tersedia("First Class"))

        return (
            f"\n{'═'*45}\n"
            f"  DETAIL PENERBANGAN\n"
            f"{'═'*45}\n"
            f"  Nomor Penerbangan : {self._flight_id}\n"
            f"  Maskapai          : {self._maskapai}\n"
            f"  Rute              : {self._asal} → {self._tujuan}\n"
            f"  Berangkat         : {self._waktu_berangkat}\n"
            f"  Tiba              : {self._waktu_tiba}\n"
            f"  Gate              : {self._gate}\n"
            f"  Status            : {self._status}\n"
            f"  Kursi Tersedia:\n"
            f"    Economy    : {kursi_ec} kursi\n"
            f"    Business   : {kursi_bc} kursi\n"
            f"    First Class: {kursi_fc} kursi\n"
            f"{'═'*45}"
        )

    def to_dict(self) -> dict:
        """Konversi ke dictionary (untuk penyimpanan)."""
        return {
            "flight_id": self._flight_id,
            "maskapai": self._maskapai,
            "asal": self._asal,
            "tujuan": self._tujuan,
            "waktu_berangkat": self._waktu_berangkat,
            "waktu_tiba": self._waktu_tiba,
            "gate": self._gate,
            "kapasitas": self._kapasitas,
            "status": self._status,
            "kursi_terpesan": self._kursi_terpesan
        }

    def __str__(self):
        return self.tampil_singkat()