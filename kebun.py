"""Kebun: mengelola tanaman, riwayat panen, statistik, dan ekspor CSV."""
import csv
from cuaca import Cuaca


class Kebun:
    KAPASITAS = 12   # jumlah lahan

    def __init__(self):
        self.__daftar_tanaman = []   # list objek Tanaman
        self.__riwayat_panen = []    # list of list (satu baris per panen)
        self.__cuaca = Cuaca()
        self.__hari = 1

    def get_daftar_tanaman(self):
        return list(self.__daftar_tanaman)

    def get_hari(self):
        return self.__hari

    def get_cuaca(self):
        return self.__cuaca.get_jenis()

    def tanam(self, t):
        """Menambah tanaman. False jika lahan penuh."""
        if len(self.__daftar_tanaman) >= self.KAPASITAS:
            return False
        self.__daftar_tanaman.append(t)
        return True

    def lanjut_hari(self):
        """Acak cuaca, lalu semua tanaman tumbuh (Polymorphism)."""
        self.__hari += 1
        self.__cuaca.ubah_cuaca()
        for t in self.__daftar_tanaman:
            t.tumbuh(self.__cuaca.get_pengaruh())

    def panen(self, t):
        """Panen tanaman matang dan catat ke riwayat."""
        if not t.siap_panen():
            return False
        self.__daftar_tanaman.remove(t)
        self.__riwayat_panen.append([
            len(self.__riwayat_panen) + 1, self.__hari, t.get_nama(),
            type(t).__name__, t.get_umur(), t.get_kadar_air(),
            self.get_cuaca(), t.get_info()])
        return True

    def get_statistik(self):
        """Total panen per nama tanaman."""
        rekap = {}
        for baris in self.__riwayat_panen:
            nama = baris[2]
            rekap[nama] = rekap.get(nama, 0) + 1
        return rekap

    def ekspor_csv(self, path):
        """Menyimpan laporan panen ke file .csv yang rapi di Excel."""
        with open(path, "w", newline="", encoding="utf-8") as f:
            f.write("sep=;\n")       # memberi tahu Excel pemisah kolomnya
            w = csv.writer(f, delimiter=";")
            w.writerow(["No", "Hari", "Nama", "Jenis", "Umur",
                        "Air (%)", "Cuaca", "Keterangan"])
            w.writerows(self.__riwayat_panen)

            # bagian rekap di bawah data
            w.writerow([])
            w.writerow(["REKAP PANEN"])
            w.writerow(["Nama", "Jumlah"])
            for nama, jumlah in self.get_statistik().items():
                w.writerow([nama, jumlah])
            w.writerow(["TOTAL", len(self.__riwayat_panen)])