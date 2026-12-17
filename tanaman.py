"""Class induk (abstract) untuk semua tanaman."""
from abc import ABC, abstractmethod


class Tanaman(ABC):
    def __init__(self, nama):
        self.__nama = nama        # private
        self._umur = 0            # protected: boleh dipakai class turunan
        self.__kadar_air = 50     # private: hanya lewat getter/setter

    # --- Getter & setter (Encapsulation) ---
    def get_nama(self):
        return self.__nama

    def get_umur(self):
        return self._umur

    def get_kadar_air(self):
        return self.__kadar_air

    def set_kadar_air(self, v):
        # Validasi: kadar air selalu di rentang 0-100
        self.__kadar_air = max(0, min(100, v))

    def siram(self, jumlah=20):
        """Menambah kadar air tanaman."""
        self.set_kadar_air(self.__kadar_air + jumlah)

    def siap_panen(self):
        """True jika umur sudah mencapai masa panen."""
        return self._umur >= self.get_masa_panen()

    def get_status(self):
        if self.siap_panen():
            return "Siap Panen"
        if self.__kadar_air < self.get_air_minimum():
            return "Kurang Air"
        return "Tumbuh"

    # --- Wajib diisi class turunan (Polymorphism) ---
    @abstractmethod
    def tumbuh(self, pengaruh):
        """Pertumbuhan satu hari sesuai pengaruh cuaca."""

    @abstractmethod
    def get_masa_panen(self):
        """Umur minimal untuk dipanen."""

    @abstractmethod
    def get_air_minimum(self):
        """Kadar air minimal agar bisa tumbuh."""

    @abstractmethod
    def get_info(self):
        """Keterangan khusus tiap jenis."""
