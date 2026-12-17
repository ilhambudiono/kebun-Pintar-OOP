"""Turunan Tanaman: Sayuran (cepat panen)."""
from tanaman import Tanaman


class Sayuran(Tanaman):
    def __init__(self, nama, masa_panen=6):
        super().__init__(nama)              # pakai constructor induk
        self.__masa_panen = masa_panen

    def get_masa_panen(self):
        return self.__masa_panen

    def get_air_minimum(self):
        return 30

    def tumbuh(self, pengaruh):
        """Override: air berubah sesuai cuaca, tumbuh jika air cukup."""
        self.set_kadar_air(self.get_kadar_air() + pengaruh["air"])
        if self.get_kadar_air() >= self.get_air_minimum():
            self._umur += pengaruh["tumbuh"]

    def get_info(self):
        return f"Bisa dipanen mulai umur {self.__masa_panen}"