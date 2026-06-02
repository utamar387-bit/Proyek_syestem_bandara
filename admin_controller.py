"""
controllers/admin_controller.py
================================
Menu dan logika bisnis untuk Admin Sistem.
"""

from penerbangan import Penerbangan, STATUS_PENERBANGAN
from tiket import Promo, HARGA_DASAR
from laporan import Laporan
from helper import (
    tampil_header, tekan_enter, input_str, input_menu,
    input_angka, input_ya_tidak, format_rupiah,
    validasi_datetime, bersihkan_layar
)


class AdminController:
    """Menangani semua operasi menu Admin."""

    def __init__(self, db, admin):
        self._db = db
        self._admin = admin

    def jalankan(self):
        """Loop utama menu Admin."""
        while True:
            bersihkan_layar()
            print(self._admin.menu())
            pilihan = input_menu("Pilihan", [str(i) for i in range(1, 13)])

            if pilihan == "1":
                self._tambah_penerbangan()
            elif pilihan == "2":
                self._lihat_penerbangan()
            elif pilihan == "3":
                self._ubah_jadwal()
            elif pilihan == "4":
                self._hapus_penerbangan()
            elif pilihan == "5":
                self._kelola_tiket()
            elif pilihan == "6":
                self._kelola_harga()
            elif pilihan == "7":
                self._kelola_promo()
            elif pilihan == "8":
                self._validasi_pembayaran()
            elif pilihan == "9":
                self._kelola_refund()
            elif pilihan == "10":
                self._lihat_penumpang()
            elif pilihan == "11":
                self._cetak_laporan()
            elif pilihan == "12":
                break   # kembali ke menu utama → logout ditangani di main

    # ── 1. Tambah Penerbangan ────────────────────────────────────────
    def _tambah_penerbangan(self):
        tampil_header("TAMBAH PENERBANGAN BARU")

        flight_id = input_str("Nomor Penerbangan (cth: GA999)", 3, 10).upper()
        if self._db.cari_penerbangan(flight_id):
            print("  ⚠  Nomor penerbangan sudah ada!")
            tekan_enter()
            return

        maskapai = input_str("Nama Maskapai", 3, 50)
        asal = input_str("Kota Asal (kode bandara, cth: CGK)", 3, 5).upper()
        tujuan = input_str("Kota Tujuan (kode bandara, cth: DPS)", 3, 5).upper()

        print("  Format waktu: YYYY-MM-DD HH:MM  (contoh: 2025-12-25 08:00)")
        while True:
            waktu_brgkt = input_str("Waktu Berangkat", 16, 16)
            if validasi_datetime(waktu_brgkt):
                break
            print("  ⚠  Format tidak valid. Gunakan: YYYY-MM-DD HH:MM")

        while True:
            waktu_tiba = input_str("Waktu Tiba", 16, 16)
            if validasi_datetime(waktu_tiba):
                break
            print("  ⚠  Format tidak valid.")

        gate = input_str("Nomor Gate (cth: G1)", 1, 5).upper()

        print("\n  Kapasitas Kursi per Kelas:")
        kap_eco = int(input_angka("  Economy    (0 jika tidak ada)", 0, 500))
        kap_biz = int(input_angka("  Business   (0 jika tidak ada)", 0, 100))
        kap_fc  = int(input_angka("  First Class(0 jika tidak ada)", 0,  50))

        kapasitas = {"Economy": kap_eco, "Business": kap_biz, "First Class": kap_fc}

        pnb = Penerbangan(flight_id, maskapai, asal, tujuan,
                          waktu_brgkt, waktu_tiba, gate, kapasitas)

        if self._db.tambah_penerbangan(pnb):
            print(f"\n  ✅ Penerbangan {flight_id} berhasil ditambahkan!")
        else:
            print("  ❌ Gagal menambahkan penerbangan.")
        tekan_enter()

    # ── 2. Lihat Penerbangan ─────────────────────────────────────────
    def _lihat_penerbangan(self):
        tampil_header("DAFTAR PENERBANGAN")
        if not self._db.penerbangan:
            print("  (Belum ada data penerbangan)")
            tekan_enter()
            return

        print(f"\n  {'No':<4} {'ID':<8} {'Maskapai':<22} {'Rute':<12} {'Jadwal':<18} {'Gate':<6} {'Status'}")
        print(f"  {'─'*85}")
        for i, p in enumerate(self._db.penerbangan.values(), 1):
            rute = f"{p.asal}→{p.tujuan}"
            print(
                f"  {i:<4} {p.flight_id:<8} {p.maskapai:<22} {rute:<12} "
                f"{p.waktu_berangkat:<18} {p.gate:<6} {p.status}"
            )
        tekan_enter()

    # ── 3. Ubah Jadwal ───────────────────────────────────────────────
    def _ubah_jadwal(self):
        tampil_header("UBAH JADWAL PENERBANGAN")
        flight_id = input_str("Masukkan Nomor Penerbangan yang diubah", 2, 10).upper()
        pnb = self._db.cari_penerbangan(flight_id)

        if not pnb:
            print(f"  ❌ Penerbangan {flight_id} tidak ditemukan.")
            tekan_enter()
            return

        print(pnb.tampil_detail())
        print("\n  Kosongkan untuk tidak mengubah field tersebut.")

        print("  Format waktu: YYYY-MM-DD HH:MM")
        brgkt_baru = input("  Waktu Berangkat baru: ").strip()
        if brgkt_baru:
            if validasi_datetime(brgkt_baru):
                pnb.waktu_berangkat = brgkt_baru
            else:
                print("  ⚠  Format tidak valid, waktu berangkat tidak diubah.")

        tiba_baru = input("  Waktu Tiba baru    : ").strip()
        if tiba_baru:
            if validasi_datetime(tiba_baru):
                pnb.waktu_tiba = tiba_baru
            else:
                print("  ⚠  Format tidak valid, waktu tiba tidak diubah.")

        gate_baru = input("  Gate baru          : ").strip().upper()
        if gate_baru:
            pnb.gate = gate_baru

        print("\n  Update Status Penerbangan:")
        for i, s in enumerate(STATUS_PENERBANGAN, 1):
            print(f"    {i}. {s}")
        idx_status = input("  Pilih status (Enter untuk lewati): ").strip()
        if idx_status.isdigit():
            idx = int(idx_status) - 1
            if 0 <= idx < len(STATUS_PENERBANGAN):
                pnb.update_status(STATUS_PENERBANGAN[idx])

        print(f"\n  ✅ Data penerbangan {flight_id} telah diperbarui.")
        tekan_enter()

    # ── 4. Hapus Penerbangan ─────────────────────────────────────────
    def _hapus_penerbangan(self):
        tampil_header("HAPUS PENERBANGAN")
        flight_id = input_str("Masukkan Nomor Penerbangan yang dihapus", 2, 10).upper()

        if not self._db.cari_penerbangan(flight_id):
            print(f"  ❌ Penerbangan {flight_id} tidak ditemukan.")
            tekan_enter()
            return

        # Cek apakah ada tiket aktif
        tiket_aktif = [t for t in self._db.tiket_by_flight(flight_id)
                       if t.status in ["Pending", "Paid"]]
        if tiket_aktif:
            print(f"  ⚠  Masih ada {len(tiket_aktif)} tiket aktif untuk penerbangan ini.")
            print("     Tidak bisa dihapus sebelum tiket diselesaikan.")
            tekan_enter()
            return

        if input_ya_tidak(f"  Yakin menghapus penerbangan {flight_id}?"):
            self._db.hapus_penerbangan(flight_id)
            print(f"  ✅ Penerbangan {flight_id} berhasil dihapus.")
        else:
            print("  Penghapusan dibatalkan.")
        tekan_enter()

    # ── 5. Kelola Tiket ──────────────────────────────────────────────
    def _kelola_tiket(self):
        tampil_header("KELOLA TIKET")
        if not self._db.tiket:
            print("  (Belum ada data tiket)")
            tekan_enter()
            return

        print(f"\n  {'No':<4} {'ID Tiket':<14} {'Penumpang':<20} {'Flight':<8} {'Kelas':<14} {'Status':<12} {'Harga'}")
        print(f"  {'─'*85}")
        for i, t in enumerate(self._db.tiket.values(), 1):
            print(
                f"  {i:<4} {t.tiket_id:<14} {t.penumpang_nama:<20} {t.flight_id:<8} "
                f"{t.kelas:<14} {t.status:<12} {format_rupiah(t.harga_bayar)}"
            )
        tekan_enter()

    # ── 6. Kelola Harga Tiket ────────────────────────────────────────
    def _kelola_harga(self):
        tampil_header("KELOLA HARGA TIKET")
        print("\n  Harga Saat Ini:")
        for kelas, harga in self._db.harga_tiket.items():
            print(f"    {kelas:<14}: {format_rupiah(harga)}")

        print("\n  Masukkan harga baru (Enter untuk tidak mengubah):")
        for kelas in list(self._db.harga_tiket.keys()):
            inp = input(f"  Harga {kelas}: Rp ").strip().replace(".", "").replace(",", "")
            if inp.isdigit():
                self._db.harga_tiket[kelas] = float(inp)
                print(f"  ✅ Harga {kelas} diperbarui: {format_rupiah(float(inp))}")

        tekan_enter()

    # ── 7. Kelola Promo ──────────────────────────────────────────────
    def _kelola_promo(self):
        while True:
            tampil_header("KELOLA PROMO & DISCOUNT")
            print("  1. Lihat Semua Promo")
            print("  2. Tambah Promo Baru")
            print("  3. Nonaktifkan Promo")
            print("  0. Kembali")
            p = input_menu("Pilihan", ["0", "1", "2", "3"])

            if p == "1":
                self._lihat_promo()
            elif p == "2":
                self._tambah_promo()
            elif p == "3":
                self._nonaktifkan_promo()
            elif p == "0":
                break

    def _lihat_promo(self):
        tampil_header("DAFTAR PROMO")
        if not self._db.promo:
            print("  (Belum ada promo)")
        for promo in self._db.promo.values():
            print(promo.tampil())
            print(f"  {'─'*40}")
        tekan_enter()

    def _tambah_promo(self):
        tampil_header("TAMBAH PROMO BARU")
        kode = input_str("Kode Promo (huruf kapital)", 3, 20).upper()
        if self._db.cari_promo(kode):
            print("  ⚠  Kode promo sudah ada!")
            tekan_enter()
            return

        nama = input_str("Nama Promo", 3, 60)
        jenis_list = ["VOUCHER", "EARLY_BIRD", "HARI_BESAR", "MEMBER"]
        print(f"  Jenis: {', '.join(jenis_list)}")
        jenis = input_str("Jenis Promo", 3, 20).upper()
        diskon = input_angka("Diskon (%)", 1, 100, bulat=False)
        min_harga = input_angka("Harga Minimum Transaksi (Rp)", 0, 10_000_000, bulat=False)
        kuota = int(input_angka("Kuota Penggunaan", 1, 10000))
        keterangan = input_str("Keterangan", 1, 100)

        promo = Promo(kode, nama, jenis, diskon, min_harga, kuota, keterangan)
        if self._db.tambah_promo(promo):
            print(f"\n  ✅ Promo '{kode}' berhasil ditambahkan!")
        else:
            print("  ❌ Gagal menambahkan promo.")
        tekan_enter()

    def _nonaktifkan_promo(self):
        kode = input_str("Kode Promo yang dinonaktifkan", 3, 20).upper()
        promo = self._db.cari_promo(kode)
        if not promo:
            print("  ❌ Promo tidak ditemukan.")
        elif not promo.aktif:
            print("  ⚠  Promo sudah tidak aktif.")
        else:
            promo.nonaktifkan()
            print(f"  ✅ Promo '{kode}' telah dinonaktifkan.")
        tekan_enter()

    # ── 8. Validasi Pembayaran ───────────────────────────────────────
    def _validasi_pembayaran(self):
        tampil_header("VALIDASI PEMBAYARAN")
        tiket_id = input_str("Masukkan ID Tiket yang akan divalidasi", 3, 20).upper()

        tiket = self._db.cari_tiket(tiket_id)
        if not tiket:
            print("  ❌ Tiket tidak ditemukan.")
            tekan_enter()
            return

        pay = self._db.pembayaran_by_tiket(tiket_id)
        if not pay:
            print("  ❌ Tidak ada data pembayaran untuk tiket ini.")
            tekan_enter()
            return

        print(pay.tampil())
        print(f"\n  Status Tiket : {tiket.status}")

        if pay.status == "Menunggu":
            aksi = input_menu("Konfirmasi (1=Setujui, 2=Tolak)", ["1", "2"])
            if aksi == "1":
                pay.konfirmasi()
                tiket.bayar()
                print("  ✅ Pembayaran dikonfirmasi. Tiket status: Paid.")
            else:
                pay.tolak()
                print("  ❌ Pembayaran ditolak.")
        else:
            print(f"  Status Pembayaran sudah: {pay.status}")
        tekan_enter()

    # ── 9. Kelola Refund ─────────────────────────────────────────────
    def _kelola_refund(self):
        tampil_header("KELOLA REFUND")
        if not self._db.refund:
            print("  (Tidak ada pengajuan refund)")
            tekan_enter()
            return

        for r in self._db.refund.values():
            print(r.tampil())

        refund_id = input_str("Masukkan ID Refund yang diproses (0=Kembali)", 1, 20)
        if refund_id == "0":
            return

        refund = self._db.refund.get(refund_id.upper())
        if not refund:
            print("  ❌ ID Refund tidak ditemukan.")
        elif refund.status != "Diproses":
            print(f"  Status refund sudah: {refund.status}")
        else:
            aksi = input_menu("1=Setujui Refund, 2=Tolak Refund", ["1", "2"])
            if aksi == "1":
                refund.selesaikan()
                print(f"  ✅ Refund {format_rupiah(refund.jumlah_refund)} disetujui.")
            else:
                refund.tolak()
                print("  ❌ Refund ditolak.")
        tekan_enter()

    # ── 10. Lihat Data Penumpang ──────────────────────────────────────
    def _lihat_penumpang(self):
        tampil_header("DATA PENUMPANG")
        penumpang = [u for u in self._db.users.values() if u.role == "Penumpang"]
        if not penumpang:
            print("  (Tidak ada penumpang terdaftar)")
            tekan_enter()
            return

        print(f"\n  {'No':<4} {'Nama':<25} {'Username':<15} {'Email':<25} {'Tiket'}")
        print(f"  {'─'*80}")
        for i, p in enumerate(penumpang, 1):
            print(f"  {i:<4} {p.nama:<25} {p.username:<15} {p.email:<25} {len(p.riwayat_tiket)}")
        tekan_enter()

    # ── 11. Cetak Laporan ─────────────────────────────────────────────
    def _cetak_laporan(self):
        while True:
            tampil_header("CETAK LAPORAN")
            print("  1. Laporan Penerbangan")
            print("  2. Laporan Penumpang")
            print("  3. Laporan Tiket")
            print("  4. Laporan Pendapatan")
            print("  5. Laporan Boarding")
            print("  6. Laporan Refund")
            print("  0. Kembali")
            p = input_menu("Pilihan", ["0", "1", "2", "3", "4", "5", "6"])

            if p == "0":
                break
            laporan = Laporan(self._db)
            if p == "1":
                print(laporan.laporan_penerbangan())
            elif p == "2":
                print(laporan.laporan_penumpang())
            elif p == "3":
                print(laporan.laporan_tiket())
            elif p == "4":
                print(laporan.laporan_pendapatan())
            elif p == "5":
                print(laporan.laporan_boarding())
            elif p == "6":
                print(laporan.laporan_refund())
            tekan_enter()