"""Turunan Tanaman: Bunga (tahan kering)."""
from tanaman import Tanaman


class Bunga(Tanaman):
    def __init__(self, nama, warna):
        super().__init__(nama)
        self.__warna = warna

    def get_masa_panen(self):
        return 8

    def get_air_minimum(self):
        return 20

    def tumbuh(self, pengaruh):
        """Override: bunga menguapkan air lebih sedikit saat cuaca panas."""
        air = pengaruh["air"]
        if air < 0:
            air //= 2
        self.set_kadar_air(self.get_kadar_air() + air)
        if self.get_kadar_air() >= self.get_air_minimum():
            self._umur += pengaruh["tumbuh"]

    def get_info(self):
        return f"Bunga berwarna {self.__warna.lower()}"