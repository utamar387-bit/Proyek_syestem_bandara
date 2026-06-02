"""
controllers/checkin_controller.py
===================================
Menu dan logika bisnis untuk Petugas Check-In.
"""

from tiket import BoardingPass, Bagasi, BAGASI_GRATIS
from helper import (
    tampil_header, tekan_enter, input_str, input_menu,
    input_angka, input_ya_tidak, format_rupiah, bersihkan_layar
)


class CheckInController:
    """Menangani semua operasi menu Petugas Check-In."""

    def __init__(self, db, petugas):
        self._db = db
        self._petugas = petugas

    def jalankan(self):
        while True:
            bersihkan_layar()
            print(self._petugas.menu())
            pilihan = input_menu("Pilihan", [str(i) for i in range(1, 10)])

            if pilihan == "1":
                self._cari_penumpang()
            elif pilihan == "2":
                self._verifikasi_tiket()
            elif pilihan == "3":
                self._verifikasi_identitas()
            elif pilihan == "4":
                self._konfirmasi_kursi()
            elif pilihan == "5":
                self._input_bagasi()
            elif pilihan == "6":
                self._checkin_penumpang()
            elif pilihan == "7":
                self._cetak_boarding_pass()
            elif pilihan == "8":
                self._lihat_data_checkin()
            elif pilihan == "9":
                break

    # ── 1. Cari Penumpang ────────────────────────────────────────────
    def _cari_penumpang(self):
        tampil_header("CARI PENUMPANG")
        keyword = input_str("Masukkan nama atau username penumpang", 2, 50).lower()
        hasil = [u for u in self._db.users.values()
                 if u.role == "Penumpang" and (keyword in u.nama.lower() or keyword in u.username.lower())]

        if not hasil:
            print("  ❌ Penumpang tidak ditemukan.")
        else:
            for p in hasil:
                print(f"\n  Nama     : {p.nama}")
                print(f"  Username : {p.username}")
                print(f"  Tiket    : {p.riwayat_tiket}")
        tekan_enter()

    # ── 2. Verifikasi Tiket ───────────────────────────────────────────
    def _verifikasi_tiket(self):
        tampil_header("VERIFIKASI TIKET")
        tiket_id = input_str("Masukkan ID Tiket", 3, 20).upper()
        tiket = self._db.cari_tiket(tiket_id)

        if not tiket:
            print("  ❌ Tiket tidak ditemukan.")
            tekan_enter()
            return

        print(tiket.tampil_etiket())

        # Validasi: tiket harus Paid
        if tiket.status != "Paid":
            print(f"\n  ❌ Tiket tidak valid untuk check-in (Status: {tiket.status})")
        else:
            print("\n  ✅ Tiket valid (Status: Paid)")
        tekan_enter()

    # ── 3. Verifikasi Identitas ───────────────────────────────────────
    def _verifikasi_identitas(self):
        tampil_header("VERIFIKASI IDENTITAS")
        tiket_id = input_str("Masukkan ID Tiket", 3, 20).upper()
        tiket = self._db.cari_tiket(tiket_id)

        if not tiket:
            print("  ❌ Tiket tidak ditemukan.")
            tekan_enter()
            return

        penumpang = self._db.cari_user_by_id(tiket.penumpang_id)
        if not penumpang:
            print("  ❌ Data penumpang tidak ditemukan.")
            tekan_enter()
            return

        print(f"\n  Nama di Tiket    : {tiket.penumpang_nama}")
        print(f"  Nama di Database : {penumpang.nama}")
        print(f"  No. Identitas    : {penumpang.no_identitas}")

        no_id_input = input_str("  Masukkan No. Identitas penumpang", 6, 20).upper()
        if no_id_input == penumpang.no_identitas:
            print("  ✅ Identitas terverifikasi!")
        else:
            print("  ❌ No. identitas tidak cocok!")
        tekan_enter()

    # ── 4. Konfirmasi Kursi ───────────────────────────────────────────
    def _konfirmasi_kursi(self):
        tampil_header("KONFIRMASI KURSI")
        tiket_id = input_str("Masukkan ID Tiket", 3, 20).upper()
        tiket = self._db.cari_tiket(tiket_id)

        if not tiket:
            print("  ❌ Tiket tidak ditemukan.")
        else:
            penerbangan = self._db.cari_penerbangan(tiket.flight_id)
            print(f"\n  Kursi Terdaftar : {tiket.nomor_kursi}")
            print(f"  Kelas           : {tiket.kelas}")
            if penerbangan:
                kursi_ok = not penerbangan.cek_kursi_tersedia(tiket.nomor_kursi)
                print(f"  Status Kursi    : {'Terpesan ✅' if kursi_ok else 'Kosong ⚠'}")
        tekan_enter()

    # ── 5. Input Bagasi ───────────────────────────────────────────────
    def _input_bagasi(self):
        tampil_header("INPUT BAGASI")
        tiket_id = input_str("Masukkan ID Tiket", 3, 20).upper()
        tiket = self._db.cari_tiket(tiket_id)

        if not tiket:
            print("  ❌ Tiket tidak ditemukan.")
            tekan_enter()
            return

        berat_gratis = BAGASI_GRATIS.get(tiket.kelas, 20)
        print(f"\n  Kelas         : {tiket.kelas}")
        print(f"  Bagasi Gratis : {berat_gratis} kg")

        berat = input_angka("  Berat Bagasi Aktual (kg)", 0, 200, bulat=False)
        bagasi = Bagasi(tiket.kelas, berat)

        print(bagasi.tampil())

        if bagasi.biaya_tambahan > 0:
            print(f"\n  ⚠  Ada kelebihan bagasi! Biaya: {format_rupiah(bagasi.biaya_tambahan)}")
        else:
            print("\n  ✅ Bagasi sesuai ketentuan.")
        tekan_enter()

    # ── 6. Check-in Penumpang ─────────────────────────────────────────
    def _checkin_penumpang(self):
        tampil_header("CHECK-IN PENUMPANG")
        tiket_id = input_str("Masukkan ID Tiket", 3, 20).upper()
        tiket = self._db.cari_tiket(tiket_id)

        if not tiket:
            print("  ❌ Tiket tidak ditemukan.")
            tekan_enter()
            return

        # Validasi check-in
        if tiket.status != "Paid":
            print(f"  ❌ Tiket belum Paid (Status: {tiket.status}). Tidak bisa check-in.")
            tekan_enter()
            return
        if tiket.status_penumpang != "Belum Check-in":
            print(f"  ⚠  Penumpang sudah {tiket.status_penumpang}.")
            tekan_enter()
            return

        tiket.update_status_penumpang("Sudah Check-in")
        print(f"\n  ✅ Check-in berhasil untuk {tiket.penumpang_nama}!")
        print(f"  Tiket: {tiket_id} | Kursi: {tiket.nomor_kursi}")
        tekan_enter()

    # ── 7. Cetak Boarding Pass ────────────────────────────────────────
    def _cetak_boarding_pass(self):
        tampil_header("CETAK BOARDING PASS")
        tiket_id = input_str("Masukkan ID Tiket", 3, 20).upper()
        tiket = self._db.cari_tiket(tiket_id)

        if not tiket:
            print("  ❌ Tiket tidak ditemukan.")
            tekan_enter()
            return

        if tiket.status_penumpang != "Sudah Check-in":
            print(f"  ❌ Penumpang belum check-in (Status: {tiket.status_penumpang}).")
            tekan_enter()
            return

        # Cek apakah boarding pass sudah pernah dicetak
        bp_lama = self._db.bp_by_tiket(tiket_id)
        if bp_lama:
            print("  ℹ  Boarding pass sudah pernah dicetak. Mencetak ulang...")
            print(bp_lama.cetak())
            tekan_enter()
            return

        penerbangan = self._db.cari_penerbangan(tiket.flight_id)
        penumpang = self._db.cari_user_by_id(tiket.penumpang_id)

        pnb_info = {
            "gate": penerbangan.gate if penerbangan else "-",
            "waktu_berangkat": penerbangan.waktu_berangkat if penerbangan else "-",
            "asal": penerbangan.asal if penerbangan else "-",
            "tujuan": penerbangan.tujuan if penerbangan else "-",
        }
        no_id = penumpang.no_identitas if penumpang else "-"

        bp = BoardingPass(tiket, pnb_info, tiket.penumpang_nama, no_id)
        self._db.tambah_boarding_pass(bp)

        print(bp.cetak())
        print("\n  ✅ Boarding pass berhasil dicetak.")
        tekan_enter()

    # ── 8. Lihat Data Check-in ────────────────────────────────────────
    def _lihat_data_checkin(self):
        tampil_header("DATA CHECK-IN")
        checkin = [t for t in self._db.tiket.values()
                   if t.status_penumpang in ["Sudah Check-in", "Boarding", "Selesai Terbang"]]

        if not checkin:
            print("  (Belum ada penumpang yang check-in)")
        else:
            print(f"\n  {'No':<4} {'Tiket':<14} {'Penumpang':<22} {'Flight':<8} {'Kursi':<8} {'Status'}")
            print(f"  {'─'*75}")
            for i, t in enumerate(checkin, 1):
                print(f"  {i:<4} {t.tiket_id:<14} {t.penumpang_nama:<22} {t.flight_id:<8} {t.nomor_kursi:<8} {t.status_penumpang}")
        tekan_enter()