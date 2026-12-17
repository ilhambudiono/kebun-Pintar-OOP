"""Turunan Tanaman: Buah (boros air, punya tingkat manis)."""
from tanaman import Tanaman


class Buah(Tanaman):
    def __init__(self, nama):
        super().__init__(nama)
        self.__tingkat_manis = 0

    def get_masa_panen(self):
        return 10

    def get_air_minimum(self):
        return 40

    def tumbuh(self, pengaruh):
        """Override: butuh air lebih banyak; makin manis saat tidak hujan."""
        self.set_kadar_air(self.get_kadar_air() + pengaruh["air"] - 5)
        if self.get_kadar_air() >= self.get_air_minimum():
            self._umur += pengaruh["tumbuh"]
            if pengaruh["air"] < 0:   # cuaca panas
                self.__tingkat_manis += 1

    def get_info(self):
        return f"Rasa manis level {self.__tingkat_manis}"