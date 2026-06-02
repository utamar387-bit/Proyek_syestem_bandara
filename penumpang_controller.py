"""
controllers/penumpang_controller.py
=====================================
Menu dan logika bisnis untuk Penumpang.
Mencakup seluruh alur: booking → pembayaran → e-ticket → cancel.
"""

from tiket import Tiket, Pembayaran, Refund, Bagasi, HARGA_DASAR, BAGASI_GRATIS
from helper import (
    tampil_header, tekan_enter, input_str, input_menu,
    input_angka, input_ya_tidak, format_rupiah, pilih_dari_list,
    bersihkan_layar
)


class PenumpangController:
    """Menangani semua operasi menu Penumpang."""

    def __init__(self, db, penumpang):
        self._db = db
        self._penumpang = penumpang

    def jalankan(self):
        """Loop utama menu Penumpang."""
        while True:
            bersihkan_layar()
            print(self._penumpang.menu())
            pilihan = input_menu("Pilihan", [str(i) for i in range(1, 10)])

            if pilihan == "1":
                self._booking_tiket()
            elif pilihan == "2":
                self._lihat_tiket_saya()
            elif pilihan == "3":
                self._lihat_jadwal()
            elif pilihan == "4":
                self._status_penerbangan()
            elif pilihan == "5":
                self._gunakan_voucher()
            elif pilihan == "6":
                self._riwayat_penerbangan()
            elif pilihan == "7":
                self._cancel_tiket()
            elif pilihan == "8":
                self._profil()
            elif pilihan == "9":
                break

    # ── 1. Booking Tiket ─────────────────────────────────────────────
    def _booking_tiket(self):
        tampil_header("BOOKING TIKET PENERBANGAN")

        # LANGKAH 1: Pilih Rute
        print("\n  [LANGKAH 1] Pilih Rute Penerbangan")
        asal = input_str("Bandara Asal (kode, cth: CGK)", 3, 5).upper()
        tujuan = input_str("Bandara Tujuan (kode, cth: DPS)", 3, 5).upper()

        penerbangan_list = self._db.cari_penerbangan_by_rute(asal, tujuan)
        if not penerbangan_list:
            print(f"\n  ❌ Tidak ada penerbangan {asal} → {tujuan}.")
            tekan_enter()
            return

        # LANGKAH 2: Pilih Jadwal
        print("\n  [LANGKAH 2] Pilih Jadwal Penerbangan")
        print(f"\n  {'No':<4} {'ID':<8} {'Maskapai':<22} {'Berangkat':<18} {'Gate':<6} {'Status'}")
        print(f"  {'─'*70}")
        for i, p in enumerate(penerbangan_list, 1):
            print(f"  {i:<4} {p.flight_id:<8} {p.maskapai:<22} {p.waktu_berangkat:<18} {p.gate:<6} {p.status}")

        idx = int(input_angka("Pilih nomor penerbangan (0=Batal)", 0, len(penerbangan_list)))
        if idx == 0:
            return
        penerbangan = penerbangan_list[idx - 1]

        if penerbangan.status in ["Cancelled", "Departed", "Arrived"]:
            print(f"  ❌ Penerbangan tidak dapat dibooking (status: {penerbangan.status})")
            tekan_enter()
            return

        # LANGKAH 3: Pilih Kelas
        print("\n  [LANGKAH 3] Pilih Kelas Tiket")
        kelas_list = []
        for kelas in ["Economy", "Business", "First Class"]:
            tersedia = penerbangan.get_kursi_tersedia(kelas)
            harga = self._db.harga_tiket.get(kelas, HARGA_DASAR.get(kelas, 0))
            if tersedia:
                kelas_list.append(kelas)
                print(f"    {len(kelas_list)}. {kelas:<14} | {format_rupiah(harga):<18} | {len(tersedia)} kursi tersedia")

        if not kelas_list:
            print("  ❌ Semua kelas penuh.")
            tekan_enter()
            return

        idx_kelas = int(input_angka("Pilih kelas (0=Batal)", 0, len(kelas_list)))
        if idx_kelas == 0:
            return
        kelas = kelas_list[idx_kelas - 1]

        # LANGKAH 4: Pilih Kursi
        print(f"\n  [LANGKAH 4] Pilih Nomor Kursi ({kelas})")
        kursi_tersedia = penerbangan.get_kursi_tersedia(kelas)
        print(f"  Kursi tersedia: {', '.join(kursi_tersedia[:20])}", end="")
        if len(kursi_tersedia) > 20:
            print(f" ... (+{len(kursi_tersedia)-20} lagi)")
        else:
            print()

        nomor_kursi = input_str("Pilih nomor kursi", 2, 5).upper()
        if not penerbangan.cek_kursi_tersedia(nomor_kursi):
            print(f"  ❌ Kursi {nomor_kursi} sudah terpesan.")
            tekan_enter()
            return
        if nomor_kursi not in kursi_tersedia:
            print(f"  ❌ Kursi {nomor_kursi} tidak valid untuk kelas {kelas}.")
            tekan_enter()
            return

        # LANGKAH 5: Harga & Promo
        harga_dasar = self._db.harga_tiket.get(kelas, HARGA_DASAR.get(kelas, 0))
        print(f"\n  [LANGKAH 5] Harga Tiket")
        print(f"  Harga Dasar  : {format_rupiah(harga_dasar)}")

        # Buat tiket sementara
        tiket = Tiket(
            self._penumpang.user_id, self._penumpang.nama,
            penerbangan.flight_id, nomor_kursi, kelas, harga_dasar
        )

        # LANGKAH 6: Gunakan Promo (opsional)
        if input_ya_tidak("\n  Gunakan voucher/promo?"):
            kode = input_str("Masukkan kode promo", 3, 20).upper()
            promo = self._db.cari_promo(kode)
            if promo:
                tiket.terapkan_promo(promo)
            else:
                print("  ❌ Kode promo tidak ditemukan.")

        # LANGKAH 7: Pilih Metode Pembayaran
        print("\n  [LANGKAH 6] Pilih Metode Pembayaran")
        metode_list = ["Transfer Bank", "Kartu Kredit", "QRIS", "OVO", "GoPay", "Dana"]
        for i, m in enumerate(metode_list, 1):
            print(f"    {i}. {m}")
        idx_met = int(input_angka("Pilih metode", 1, len(metode_list)))
        metode = metode_list[idx_met - 1]

        # Ringkasan sebelum konfirmasi
        print(f"\n  {'═'*45}")
        print(f"  RINGKASAN PEMESANAN")
        print(f"  {'═'*45}")
        print(f"  Penerbangan  : {penerbangan.flight_id} ({penerbangan.maskapai})")
        print(f"  Rute         : {penerbangan.asal} → {penerbangan.tujuan}")
        print(f"  Jadwal       : {penerbangan.waktu_berangkat}")
        print(f"  Gate         : {penerbangan.gate}")
        print(f"  Kelas        : {kelas}")
        print(f"  Kursi        : {nomor_kursi}")
        print(f"  Harga Dasar  : {format_rupiah(harga_dasar)}")
        print(f"  Diskon       : {format_rupiah(harga_dasar - tiket.harga_bayar)}")
        print(f"  Total Bayar  : {format_rupiah(tiket.harga_bayar)}")
        print(f"  Metode       : {metode}")
        print(f"  {'═'*45}")

        if not input_ya_tidak("\n  Konfirmasi pemesanan?"):
            print("  Pemesanan dibatalkan.")
            tekan_enter()
            return

        # LANGKAH 8: Simpan Tiket & Pembayaran
        penerbangan.pesan_kursi(nomor_kursi, tiket.tiket_id)
        tiket.bayar()     # langsung set Paid (asumsi pembayaran online realtime)

        pembayaran = Pembayaran(tiket.tiket_id, tiket.harga_bayar, metode)
        pembayaran.konfirmasi()

        self._db.tambah_tiket(tiket)
        self._db.tambah_pembayaran(pembayaran)
        self._penumpang.tambah_tiket(tiket.tiket_id)

        # LANGKAH 9: Cetak E-Ticket
        print(tiket.tampil_etiket())
        print("\n  ✅ Booking berhasil! Simpan ID Tiket Anda.")
        tekan_enter()

    # ── 2. Lihat Tiket Saya ───────────────────────────────────────────
    def _lihat_tiket_saya(self):
        tampil_header("TIKET SAYA")
        tiket_list = self._db.tiket_by_penumpang(self._penumpang.user_id)

        if not tiket_list:
            print("  (Anda belum memiliki tiket)")
            tekan_enter()
            return

        for t in tiket_list:
            print(t.tampil_etiket())
        tekan_enter()

    # ── 3. Lihat Jadwal Penerbangan ────────────────────────────────────
    def _lihat_jadwal(self):
        tampil_header("JADWAL PENERBANGAN")
        if not self._db.penerbangan:
            print("  (Tidak ada penerbangan)")
            tekan_enter()
            return

        print(f"\n  {'No':<4} {'ID':<8} {'Maskapai':<22} {'Rute':<12} {'Jadwal':<18} {'Status'}")
        print(f"  {'─'*80}")
        for i, p in enumerate(self._db.penerbangan.values(), 1):
            rute = f"{p.asal}→{p.tujuan}"
            print(f"  {i:<4} {p.flight_id:<8} {p.maskapai:<22} {rute:<12} {p.waktu_berangkat:<18} {p.status}")

        # Opsi lihat detail
        if input_ya_tidak("\n  Lihat detail penerbangan?"):
            fid = input_str("Masukkan ID Penerbangan", 2, 10).upper()
            p = self._db.cari_penerbangan(fid)
            if p:
                print(p.tampil_detail())
            else:
                print("  ❌ Penerbangan tidak ditemukan.")
        tekan_enter()

    # ── 4. Status Penerbangan ─────────────────────────────────────────
    def _status_penerbangan(self):
        tampil_header("STATUS PENERBANGAN")
        fid = input_str("Masukkan ID Penerbangan", 2, 10).upper()
        p = self._db.cari_penerbangan(fid)
        if not p:
            print("  ❌ Penerbangan tidak ditemukan.")
        else:
            print(p.tampil_detail())
        tekan_enter()

    # ── 5. Gunakan Voucher ────────────────────────────────────────────
    def _gunakan_voucher(self):
        tampil_header("INFO VOUCHER & PROMO")
        print("  Promo yang tersedia:\n")
        for promo in self._db.promo.values():
            if promo.aktif and promo.sisa_penggunaan > 0:
                print(f"  Kode: {promo.kode}")
                print(promo.tampil())
                print()
        print("  Gunakan kode promo saat booking tiket.")
        tekan_enter()

    # ── 6. Riwayat Penerbangan ────────────────────────────────────────
    def _riwayat_penerbangan(self):
        tampil_header("RIWAYAT PENERBANGAN")
        tiket_list = self._db.tiket_by_penumpang(self._penumpang.user_id)

        if not tiket_list:
            print("  (Belum ada riwayat)")
            tekan_enter()
            return

        selesai = [t for t in tiket_list if t.status_penumpang == "Selesai Terbang"]
        print(f"  Total tiket   : {len(tiket_list)}")
        print(f"  Selesai terbang: {len(selesai)}\n")

        for t in tiket_list:
            p = self._db.cari_penerbangan(t.flight_id)
            rute = f"{p.asal} → {p.tujuan}" if p else "N/A"
            print(f"  {t.tiket_id}  |  {rute}  |  {t.kelas}  |  {t.status}  |  {t.status_penumpang}")
        tekan_enter()

    # ── 7. Cancel Tiket ───────────────────────────────────────────────
    def _cancel_tiket(self):
        tampil_header("CANCEL TIKET")

        tiket_list = [t for t in self._db.tiket_by_penumpang(self._penumpang.user_id)
                      if t.status == "Paid"]
        if not tiket_list:
            print("  (Tidak ada tiket aktif yang bisa dicancel)")
            tekan_enter()
            return

        for i, t in enumerate(tiket_list, 1):
            print(f"  {i}. {t.tiket_id}  |  {t.flight_id}  |  {t.kelas}  |  {format_rupiah(t.harga_bayar)}")

        idx = int(input_angka("Pilih nomor tiket (0=Batal)", 0, len(tiket_list)))
        if idx == 0:
            return

        tiket = tiket_list[idx - 1]

        # Validasi: tidak bisa cancel jika sudah boarding
        if tiket.status_penumpang in ["Boarding", "Selesai Terbang"]:
            print(f"  ❌ Tiket tidak dapat dicancel (status: {tiket.status_penumpang})")
            tekan_enter()
            return

        jumlah_refund = tiket.harga_bayar * 0.75
        print(f"\n  ⚠  Refund 75% = {format_rupiah(jumlah_refund)}")
        print(f"  (Dari total {format_rupiah(tiket.harga_bayar)})")

        if not input_ya_tidak("  Yakin cancel tiket?"):
            print("  Cancel dibatalkan.")
            tekan_enter()
            return

        # Proses cancel
        if tiket.cancel():
            refund_jml = tiket.refund()
            # Bebaskan kursi
            p = self._db.cari_penerbangan(tiket.flight_id)
            if p:
                p.batalkan_kursi(tiket.nomor_kursi)

            # Buat data refund
            refund = Refund(tiket.tiket_id, tiket.penumpang_nama, refund_jml)
            self._db.tambah_refund(refund)
            self._penumpang.hapus_tiket(tiket.tiket_id)

            print(f"\n  ✅ Tiket berhasil dicancel.")
            print(f"  Refund {format_rupiah(refund_jml)} sedang diproses.")
            print(f"  ID Refund: {refund.refund_id}")
        else:
            print("  ❌ Gagal melakukan cancel.")
        tekan_enter()

    # ── 8. Profil ─────────────────────────────────────────────────────
    def _profil(self):
        tampil_header("PROFIL SAYA")
        print(self._penumpang.profil())
        tekan_enter()