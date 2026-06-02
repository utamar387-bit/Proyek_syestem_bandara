"""
controllers/manager_controller.py
====================================
Menu dan logika bisnis untuk Manager Bandara.
"""

from laporan import Laporan
from helper import (
    tampil_header, tekan_enter, input_menu, format_rupiah, bersihkan_layar
)


class ManagerController:
    """Menangani semua operasi menu Manager Bandara."""

    def __init__(self, db, manager):
        self._db = db
        self._manager = manager

    def jalankan(self):
        while True:
            bersihkan_layar()
            print(self._manager.menu())
            pilihan = input_menu("Pilihan", [str(i) for i in range(1, 10)])

            laporan = Laporan(self._db)

            if pilihan == "1":
                print(laporan.laporan_penerbangan())
                tekan_enter()
            elif pilihan == "2":
                print(laporan.laporan_penumpang())
                tekan_enter()
            elif pilihan == "3":
                print(laporan.laporan_tiket())
                tekan_enter()
            elif pilihan == "4":
                print(laporan.laporan_boarding())
                tekan_enter()
            elif pilihan == "5":
                print(laporan.laporan_refund())
                tekan_enter()
            elif pilihan == "6":
                print(laporan.laporan_pendapatan())
                tekan_enter()
            elif pilihan == "7":
                print(laporan.statistik_penerbangan())
                tekan_enter()
            elif pilihan == "8":
                self._cetak_semua_laporan(laporan)
            elif pilihan == "9":
                break

    def _cetak_semua_laporan(self, laporan: Laporan):
        tampil_header("LAPORAN LENGKAP BANDARA")
        print(laporan.laporan_penerbangan())
        print(laporan.laporan_penumpang())
        print(laporan.laporan_tiket())
        print(laporan.laporan_pendapatan())
        print(laporan.laporan_boarding())
        print(laporan.laporan_refund())
        print(laporan.statistik_penerbangan())
        tekan_enter()

