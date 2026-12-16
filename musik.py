"""Backsound santai sekitar 80 detik, dibuat lewat kode (bergaya kotak musik)."""
import ctypes
import math
import os
import tempfile
import wave
from array import array

RATE = 16000
KETUK = 0.625            # detik per ketukan
AKOR = {"C": (48, 52, 55), "G": (43, 47, 50), "Am": (45, 48, 52),
        "F": (41, 45, 48), "Dm": (50, 53, 57), "Em": (52, 55, 59)}
# tiap bagian: urutan akor dan dua pola melodi (None = nada ditahan)
_ = None
A = ("C G Am F C G F G", [[0, _, 1, _, 2, _, 1, _], [2, _, _, 3, 2, _, 1, _]])
B = ("F G Em Am Dm G C C", [[3, _, 2, 1, _, 2, _, _], [1, 2, 3, _, 4, _, 3, _]])
C = ("Am F C G Am F G G", [[2, _, _, _, 4, _, 3, _], [0, 1, 2, 3, 4, _, _, _]])


class Musik:
    def __init__(self):
        self.__aktif = False
        self.__winmm = getattr(ctypes, "windll", None)   # hanya ada di Windows
        if self.__winmm:
            path = os.path.join(tempfile.gettempdir(), "kebun_musik_v2.wav")
            try:
                if not os.path.exists(path):
                    self.__buat_wav(path)
                self.__perintah(f'open "{path}" type mpegvideo alias bgm')
                self.ganti_aktif()
            except OSError:
                pass

    def __perintah(self, teks):
        self.__winmm.winmm.mciSendStringW(teks, None, 0, None)

    def ganti_aktif(self):
        """Nyalakan / matikan musik."""
        if self.__winmm:
            self.__aktif = not self.__aktif
            self.__perintah("play bgm repeat" if self.__aktif else "pause bgm")
        return self.__aktif

    def tutup(self):
        """Menutup audio latar saat halaman dihancurkan agar tidak bentrok."""
        if self.__winmm:
            self.__perintah("close bgm")
            self.__aktif = False

    def __nada(self, buf, mulai, lama, midi, keras):
        """Menambahkan satu nada ke buffer."""
        f = 440 * 2 ** ((midi - 69) / 12)
        awal, n = int(mulai * RATE), int(lama * RATE)
        for i in range(min(n, len(buf) - awal)):
            t = i / RATE
            amplop = min(i / 200, 1) * math.exp(-2.5 * t) * min((n - i) / 400, 1)
            sudut = 2 * math.pi * f * t
            buf[awal + i] += keras * amplop * (math.sin(sudut) + 0.3 * math.sin(2 * sudut))

    def __buat_wav(self, path):
        lagu = [A, B, C, A]
        bar = 4 * KETUK
        buf = [0.0] * int(len(lagu) * 8 * bar * RATE)
        for s, (akor, pola) in enumerate(lagu):
            for b, nama in enumerate(akor.split()):
                waktu = (s * 8 + b) * bar
                r, t, q = AKOR[nama]
                self.__nada(buf, waktu, 2 * KETUK, r - 12, 4000)             # bas
                self.__nada(buf, waktu + 2 * KETUK, 2 * KETUK, q - 12, 3000)
                for i, m in enumerate((r, q, t + 12, q)):                    # iringan
                    self.__nada(buf, waktu + i * KETUK, KETUK * 1.5, m, 1600)
                nada = (r + 24, t + 24, q + 24, r + 36, t + 36)
                motif = pola[b % 2]
                for i, p in enumerate(motif):                                # melodi
                    if p is None:
                        continue
                    panjang = 1
                    while i + panjang < 8 and motif[i + panjang] is None:
                        panjang += 1
                    self.__nada(buf, waktu + i * KETUK / 2,
                                panjang * KETUK / 2 + 0.2, nada[p], 3200)
        data = array("h", (max(-32000, min(32000, int(v))) for v in buf))
        with wave.open(path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(data.tobytes())