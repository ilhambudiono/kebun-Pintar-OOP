"""Efek suara pendek. Nada dibuat lewat kode, jadi tidak perlu file audio dari luar."""
import math, os, struct, tempfile, wave

try:
    import winsound          # bawaan Python di Windows
except ImportError:
    winsound = None          # di OS lain game tetap jalan tanpa suara


class Suara:
    NADA = {"tanam": [330, 440], "siram": [880, 700, 880],
            "panen": [523, 659, 784, 1047], "hari": [392, 523],
            "salah": [220, 165]}

    def __init__(self):
        self.__aktif = True

    def ganti_aktif(self):
        """Nyalakan / matikan suara."""
        self.__aktif = not self.__aktif
        return self.__aktif

    def putar(self, nama):
        if not (winsound and self.__aktif):
            return
        path = os.path.join(tempfile.gettempdir(), f"kebun_{nama}.wav")
        if not os.path.exists(path):
            self.__buat_wav(path, self.NADA[nama])
        # SND_ASYNC: suara diputar tanpa membuat game berhenti
        winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)

    def __buat_wav(self, path, nada):
        """Menyusun gelombang sinus 0,09 detik untuk tiap nada."""
        rate, n = 22050, 2000
        data = bytearray()
        for f in nada:
            for i in range(n):
                volume = 9000 * (1 - i / n)     # mengecil agar halus
                data += struct.pack("<h", int(volume * math.sin(2 * math.pi * f * i / rate)))
        with wave.open(path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(bytes(data))
