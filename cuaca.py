"""
=============================================================================
FILE: cuaca.py
PERAN: Pengelola sistem cuaca dinamis harian (Cerah, Hujan, Kemarau) yang
       memengaruhi kadar air dan kecepatan tumbuh tanaman.
PILAR PBO UTAMA:
  1. [ENCAPSULATION] : Atribut __jenis dan tabel __pengaruh dibuat private;
                       get_pengaruh() mengembalikan salinan dict agar data
                       asli tidak bisa diubah dari luar class.
=============================================================================
"""
import random


class Cuaca:
    """Mengelola kondisi cuaca harian dan faktor pengaruhnya terhadap tanaman."""

    def __init__(self):
        """Inisialisasi cuaca awal Cerah beserta tabel pengaruh air dan pertumbuhan."""
        # [ENCAPSULATION] Atribut private kondisi cuaca & tabel pengaruhnya
        self.__jenis = "Cerah"
        # dictionary: jenis cuaca -> perubahan air & poin tumbuh per hari
        self.__pengaruh = {
            "Cerah":   {"air": -15, "tumbuh": 2},
            "Hujan":   {"air": 20,  "tumbuh": 3},
            "Kemarau": {"air": -30, "tumbuh": 1},
        }

    def get_jenis(self):
        """[ENCAPSULATION] Mengembalikan nama kondisi cuaca saat ini."""
        return self.__jenis

    def ubah_cuaca(self):
        """Mengacak kondisi cuaca berikutnya berdasarkan bobot probabilitas (5:3:2)."""
        self.__jenis = random.choices(list(self.__pengaruh), weights=[5, 3, 2])[0]

    def get_pengaruh(self):
        """[ENCAPSULATION] Mengembalikan salinan dictionary pengaruh cuaca agar data asli aman."""
        return dict(self.__pengaruh[self.__jenis])