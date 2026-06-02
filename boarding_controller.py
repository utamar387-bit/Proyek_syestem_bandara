"""
controllers/boarding_controller.py
=====================================
Menu dan logika bisnis untuk Petugas Boarding.
"""

from helper import (
    tampil_header, tekan_enter, input_str, input_menu,
    input_ya_tidak, input_angka, bersihkan_layar
)


class BoardingController:
    """Menangani semua operasi menu Petugas Boarding."""

    def __init__(self, db, petugas):
        self._db = db
        self._petugas = petugas

    def jalankan(self):
        while True:
            bersihkan_layar()
            print(self._petugas.menu())
            pilihan = input_menu("Pilihan", [str(i) for i in range(1, 8)])

            if pilihan == "1":
                self._lihat_daftar_boarding()
            elif pilihan == "2":
                self._scan_boarding_pass()
            elif pilihan == "3":
                self._validasi_gate()
            elif pilihan == "4":
                self._boarding_penumpang()
            elif pilihan == "5":
                self._tutup_gate()
            elif pilihan == "6":
                self._update_status()
            elif pilihan == "7":
                break

    # ── 1. Lihat Daftar Boarding ─────────────────────────────────────
    def _lihat_daftar_boarding(self):
        tampil_header("DAFTAR BOARDING")
        # Penumpang yang sudah check-in (siap boarding)
        siap = [t for t in self._db.tiket.values()
                if t.status_penumpang == "Sudah Check-in"]

        if not siap:
            print("  (Tidak ada penumpang yang siap boarding)")
        else:
            print(f"\n  {'No':<4} {'Tiket':<14} {'Penumpang':<22} {'Flight':<8} {'Kursi':<8}")
            print(f"  {'─'*65}")
            for i, t in enumerate(siap, 1):
                print(f"  {i:<4} {t.tiket_id:<14} {t.penumpang_nama:<22} {t.flight_id:<8} {t.nomor_kursi}")
        print(f"\n  Total siap boarding: {len(siap)}")
        tekan_enter()

    # ── 2. Scan Boarding Pass ────────────────────────────────────────
    def _scan_boarding_pass(self):
        tampil_header("SCAN BOARDING PASS")
        bp_id = input_str("Masukkan ID Boarding Pass", 3, 20).upper()
        bp = self._db.boarding_pass.get(bp_id)

        if not bp:
            print("  ❌ Boarding pass tidak ditemukan.")
            tekan_enter()
            return

        print(bp.cetak())

        tiket = self._db.cari_tiket(bp.tiket_id)
        if tiket:
            print(f"\n  Status Penumpang : {tiket.status_penumpang}")
            if tiket.status_penumpang == "Sudah Check-in":
                print("  ✅ Boarding pass valid. Penumpang siap boarding.")
            elif tiket.status_penumpang == "Boarding":
                print("  ⚠  Penumpang sudah boarding.")
            else:
                print(f"  ❌ Status tidak sesuai: {tiket.status_penumpang}")
        tekan_enter()

    # ── 3. Validasi Gate ─────────────────────────────────────────────
    def _validasi_gate(self):
        tampil_header("VALIDASI GATE")
        flight_id = input_str("Masukkan ID Penerbangan", 2, 10).upper()
        pnb = self._db.cari_penerbangan(flight_id)

        if not pnb:
            print("  ❌ Penerbangan tidak ditemukan.")
            tekan_enter()
            return

        print(f"\n  Penerbangan  : {pnb.flight_id}")
        print(f"  Rute         : {pnb.asal} → {pnb.tujuan}")
        print(f"  Jadwal       : {pnb.waktu_berangkat}")
        print(f"  Gate Terdaftar: {pnb.gate}")
        print(f"  Gate Petugas  : {self._petugas.nomor_gate}")

        if pnb.gate == self._petugas.nomor_gate:
            print("\n  ✅ Gate sesuai. Proses boarding dapat dilanjutkan.")
        else:
            print(f"\n  ⚠  Gate tidak sesuai! Pastikan Anda di gate yang benar.")
        tekan_enter()

    # ── 4. Boarding Penumpang ────────────────────────────────────────
    def _boarding_penumpang(self):
        tampil_header("BOARDING PENUMPANG")
        tiket_id = input_str("Masukkan ID Tiket", 3, 20).upper()
        tiket = self._db.cari_tiket(tiket_id)

        if not tiket:
            print("  ❌ Tiket tidak ditemukan.")
            tekan_enter()
            return

        # Validasi: harus sudah check-in
        if tiket.status_penumpang != "Sudah Check-in":
            print(f"  ❌ Penumpang belum check-in (Status: {tiket.status_penumpang})")
            print("  Penumpang harus check-in terlebih dahulu sebelum boarding.")
            tekan_enter()
            return

        # Validasi: tiket harus Paid
        if tiket.status != "Paid":
            print(f"  ❌ Tiket tidak valid (Status tiket: {tiket.status})")
            tekan_enter()
            return

        tiket.update_status_penumpang("Boarding")

        # Update boarding pass
        bp = self._db.bp_by_tiket(tiket_id)
        if bp:
            bp.set_boarding()

        print(f"\n  ✅ {tiket.penumpang_nama} diizinkan boarding!")
        print(f"  Penerbangan : {tiket.flight_id} | Kursi : {tiket.nomor_kursi}")
        tekan_enter()

    # ── 5. Tutup Gate ────────────────────────────────────────────────
    def _tutup_gate(self):
        tampil_header("TUTUP GATE BOARDING")
        flight_id = input_str("Masukkan ID Penerbangan", 2, 10).upper()
        pnb = self._db.cari_penerbangan(flight_id)

        if not pnb:
            print("  ❌ Penerbangan tidak ditemukan.")
            tekan_enter()
            return

        # Tampilkan ringkasan
        tiket_list = self._db.tiket_by_flight(flight_id)
        sudah_boarding = sum(1 for t in tiket_list if t.status_penumpang == "Boarding")
        belum_boarding = sum(1 for t in tiket_list if t.status_penumpang == "Sudah Check-in")

        print(f"\n  Penerbangan    : {flight_id}")
        print(f"  Sudah Boarding : {sudah_boarding} penumpang")
        print(f"  Belum Boarding : {belum_boarding} penumpang")

        if not input_ya_tidak("\n  Yakin menutup gate boarding?"):
            print("  Penutupan gate dibatalkan.")
            tekan_enter()
            return

        pnb.update_status("Departed")
        # Set penumpang yang boarding → Selesai Terbang
        for t in tiket_list:
            if t.status_penumpang == "Boarding":
                t.update_status_penumpang("Selesai Terbang")

        print(f"\n  ✅ Gate ditutup. Penerbangan {flight_id} status: Departed.")
        tekan_enter()

    # ── 6. Update Status Boarding ────────────────────────────────────
    def _update_status(self):
        tampil_header("UPDATE STATUS BOARDING")
        tiket_id = input_str("Masukkan ID Tiket", 3, 20).upper()
        tiket = self._db.cari_tiket(tiket_id)

        if not tiket:
            print("  ❌ Tiket tidak ditemukan.")
        else:
            status_list = ["Belum Check-in", "Sudah Check-in", "Boarding", "Selesai Terbang"]
            for i, s in enumerate(status_list, 1):
                print(f"  {i}. {s}")
            idx_str = input("  Pilih status: ").strip()
            if idx_str.isdigit() and 1 <= int(idx_str) <= len(status_list):
                tiket.update_status_penumpang(status_list[int(idx_str) - 1])
                print(f"  ✅ Status penumpang diperbarui: {status_list[int(idx_str)-1]}")
            else:
                print("  ⚠  Pilihan tidak valid.")
        tekan_enter()