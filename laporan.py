"""
models/laporan.py
=================
Class Laporan untuk mencetak berbagai laporan sistem bandara.
"""

from datetime import datetime


class Laporan:
    """
    Menghasilkan berbagai jenis laporan dari data yang ada di database.
    """

    def __init__(self, database):
        """
        Parameters:
            database : objek Database yang berisi semua data sistem
        """
        self._db = database
        self._waktu_cetak = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def _header(self, judul: str) -> str:
        """Cetak header laporan."""
        return (
            f"\n{'═'*55}\n"
            f"  🖨  {judul}\n"
            f"  Dicetak: {self._waktu_cetak}\n"
            f"{'═'*55}"
        )

    # ── Laporan Penerbangan ──────────────────────────────────────────
    def laporan_penerbangan(self) -> str:
        """Laporan semua penerbangan yang terdaftar."""
        lines = [self._header("LAPORAN PENERBANGAN")]
        penerbangan = self._db.penerbangan.values()
        if not penerbangan:
            lines.append("  (Tidak ada data penerbangan)")
        else:
            lines.append(f"\n  {'ID':<10} {'Maskapai':<22} {'Rute':<15} {'Jadwal':<18} {'Status'}")
            lines.append(f"  {'─'*80}")
            for p in penerbangan:
                rute = f"{p.asal}→{p.tujuan}"
                lines.append(
                    f"  {p.flight_id:<10} {p.maskapai:<22} {rute:<15} "
                    f"{p.waktu_berangkat:<18} {p.status}"
                )
        lines.append(f"\n  Total Penerbangan: {len(self._db.penerbangan)}")
        lines.append(f"{'═'*55}")
        return "\n".join(lines)

    # ── Laporan Penumpang ────────────────────────────────────────────
    def laporan_penumpang(self) -> str:
        """Laporan semua penumpang terdaftar."""
        lines = [self._header("LAPORAN DATA PENUMPANG")]
        penumpang = [u for u in self._db.users.values() if u.role == "Penumpang"]
        if not penumpang:
            lines.append("  (Tidak ada penumpang terdaftar)")
        else:
            lines.append(f"\n  {'Nama':<25} {'Username':<15} {'Tiket':<8}")
            lines.append(f"  {'─'*55}")
            for p in penumpang:
                lines.append(
                    f"  {p.nama:<25} {p.username:<15} {len(p.riwayat_tiket):<8}"
                )
        lines.append(f"\n  Total Penumpang: {len(penumpang)}")
        lines.append(f"{'═'*55}")
        return "\n".join(lines)

    # ── Laporan Tiket ────────────────────────────────────────────────
    def laporan_tiket(self) -> str:
        """Laporan semua tiket yang pernah dibuat."""
        lines = [self._header("LAPORAN DATA TIKET")]
        tiket_list = self._db.tiket.values()
        if not tiket_list:
            lines.append("  (Tidak ada tiket)")
        else:
            lines.append(f"\n  {'ID Tiket':<14} {'Penumpang':<20} {'Flight':<10} {'Kelas':<14} {'Status':<12} {'Harga'}")
            lines.append(f"  {'─'*80}")
            for t in tiket_list:
                lines.append(
                    f"  {t.tiket_id:<14} {t.penumpang_nama:<20} {t.flight_id:<10} "
                    f"{t.kelas:<14} {t.status:<12} Rp {t.harga_bayar:,.0f}"
                )

        # Ringkasan status
        statuses = {}
        for t in tiket_list:
            statuses[t.status] = statuses.get(t.status, 0) + 1

        lines.append(f"\n  Ringkasan Status:")
        for s, jumlah in statuses.items():
            lines.append(f"    {s:<12}: {jumlah}")
        lines.append(f"  Total Tiket   : {len(self._db.tiket)}")
        lines.append(f"{'═'*55}")
        return "\n".join(lines)

    # ── Laporan Pendapatan ───────────────────────────────────────────
    def laporan_pendapatan(self) -> str:
        """Analisis pendapatan dari tiket yang sudah dibayar."""
        lines = [self._header("LAPORAN ANALISIS PENDAPATAN")]

        total_pendapatan = 0.0
        total_diskon = 0.0
        total_refund = 0.0
        per_kelas = {"Economy": 0.0, "Business": 0.0, "First Class": 0.0}

        for t in self._db.tiket.values():
            if t.status in ["Paid"]:
                total_pendapatan += t.harga_bayar
                total_diskon += t.harga_dasar - t.harga_bayar
                per_kelas[t.kelas] = per_kelas.get(t.kelas, 0) + t.harga_bayar

        for r in self._db.refund.values():
            if r.status == "Selesai":
                total_refund += r.jumlah_refund

        pendapatan_bersih = total_pendapatan - total_refund

        lines.append(f"\n  Pendapatan Kotor  : Rp {total_pendapatan:>15,.0f}")
        lines.append(f"  Total Diskon      : Rp {total_diskon:>15,.0f}")
        lines.append(f"  Total Refund      : Rp {total_refund:>15,.0f}")
        lines.append(f"  {'─'*42}")
        lines.append(f"  Pendapatan Bersih : Rp {pendapatan_bersih:>15,.0f}")
        lines.append(f"\n  Pendapatan per Kelas:")
        for kelas, jml in per_kelas.items():
            lines.append(f"    {kelas:<14}: Rp {jml:>12,.0f}")
        lines.append(f"{'═'*55}")
        return "\n".join(lines)

    # ── Laporan Boarding ─────────────────────────────────────────────
    def laporan_boarding(self) -> str:
        """Laporan status boarding penumpang."""
        lines = [self._header("LAPORAN STATUS BOARDING")]

        bp_list = self._db.boarding_pass.values()
        if not bp_list:
            lines.append("  (Tidak ada data boarding)")
        else:
            lines.append(f"\n  {'ID BP':<14} {'Penumpang':<22} {'Flight':<10} {'Kursi':<8} {'Status'}")
            lines.append(f"  {'─'*70}")
            for bp in bp_list:
                lines.append(
                    f"  {bp.bp_id:<14} {bp._penumpang_nama:<22} "
                    f"{bp.flight_id:<10} {bp.nomor_kursi:<8} {bp.status_boarding}"
                )

        total_sudah = sum(1 for bp in bp_list if bp.status_boarding == "Sudah Boarding")
        total_belum = sum(1 for bp in bp_list if bp.status_boarding == "Menunggu")
        lines.append(f"\n  Sudah Boarding : {total_sudah}")
        lines.append(f"  Belum Boarding : {total_belum}")
        lines.append(f"{'═'*55}")
        return "\n".join(lines)

    # ── Laporan Refund ───────────────────────────────────────────────
    def laporan_refund(self) -> str:
        """Laporan semua pengajuan refund."""
        lines = [self._header("LAPORAN DATA REFUND")]
        refund_list = self._db.refund.values()

        if not refund_list:
            lines.append("  (Tidak ada pengajuan refund)")
        else:
            lines.append(f"\n  {'ID Refund':<14} {'Penumpang':<22} {'Jumlah':>14} {'Status'}")
            lines.append(f"  {'─'*65}")
            for r in refund_list:
                lines.append(
                    f"  {r.refund_id:<14} {r.penumpang_nama:<22} "
                    f"Rp {r.jumlah_refund:>10,.0f}  {r.status}"
                )

        total = sum(r.jumlah_refund for r in refund_list if r.status == "Selesai")
        lines.append(f"\n  Total Refund Selesai: Rp {total:,.0f}")
        lines.append(f"{'═'*55}")
        return "\n".join(lines)

    # ── Statistik Penerbangan ────────────────────────────────────────
    def statistik_penerbangan(self) -> str:
        """Statistik ringkas semua penerbangan."""
        lines = [self._header("STATISTIK PENERBANGAN")]

        status_count = {}
        for p in self._db.penerbangan.values():
            status_count[p.status] = status_count.get(p.status, 0) + 1

        lines.append(f"\n  Distribusi Status Penerbangan:")
        for s, jumlah in status_count.items():
            bar = "█" * jumlah
            lines.append(f"  {s:<14}: {bar} ({jumlah})")

        total_penumpang = sum(
            p.total_kursi_terpesan() for p in self._db.penerbangan.values()
        )
        lines.append(f"\n  Total Penumpang Aktif : {total_penumpang}")
        lines.append(f"  Total Penerbangan     : {len(self._db.penerbangan)}")
        lines.append(f"{'═'*55}")
        return "\n".join(lines)