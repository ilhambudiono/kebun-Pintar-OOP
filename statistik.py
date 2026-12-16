"""
=============================================================================
FILE: statistik.py
PERAN: Jendela pop-up laporan statistik hasil panen (kartu ringkasan,
       grafik batang per tanaman, dan diagram donat persentase per jenis).
PILAR PBO UTAMA:
  1. [INHERITANCE]   : Class HalamanStatistik mewarisi tk.Toplevel sebagai
                       jendela anak di atas aplikasi utama.
  2. [ENCAPSULATION] : Data riwayat panen (__data) dan helper menggambar
                       (__teks, __kotak, __grafik_batang, __diagram_donat)
                       dibuat private.
=============================================================================
"""
import math
import tkinter as tk

# Mapping nama tanaman -> (jenis kategori, warna batang grafik)
TANAMAN = {
    "Bayam": ("Sayuran", "#27ae60"), "Wortel": ("Sayuran", "#e67e22"),
    "Stroberi": ("Buah", "#e84393"), "Tomat": ("Buah", "#e74c3c"),
    "Mawar": ("Bunga", "#c0392b"), "Matahari": ("Bunga", "#f1c40f"),
}
WARNA_JENIS = {"Sayuran": "#27ae60", "Buah": "#e74c3c", "Bunga": "#8e44ad"}
KAYU, KREM = "#5c3a21", "#fff8e1"


# [INHERITANCE] Mewarisi tk.Toplevel untuk membuat jendela pop-up statistik
class HalamanStatistik(tk.Toplevel):
    """Menampilkan visualisasi statistik panen dalam grafik batang & diagram donat."""

    def __init__(self, induk, data):
        super().__init__(induk)
        self.title("Statistik Panen")
        self.resizable(False, False)
        self.kanvas = tk.Canvas(self, width=700, height=470, bg=KREM,
                                highlightthickness=0)
        self.kanvas.pack()
        # [ENCAPSULATION] Menyimpan dictionary riwayat panen secara private
        self.__data = data            # format dict: nama_tanaman -> jumlah_panen
        self.__gambar()

    # =========================================================================
    # HELPER MENGGAMBAR PRIVATE — [ENCAPSULATION]
    # =========================================================================
    def __teks(self, x, y, isi, ukuran=10, warna=KAYU, tebal="bold"):
        """Helper menggambar teks pada kanvas statistik."""
        self.kanvas.create_text(x, y, text=isi, fill=warna,
                                font=("Segoe UI", ukuran, tebal))

    def __kotak(self, x1, y1, x2, y2):
        """Helper menggambar kartu putih berbingkai krem."""
        self.kanvas.create_rectangle(x1, y1, x2, y2, fill="white",
                                     outline="#d9c3a5", width=2)

    def __gambar(self):
        """Merender header, 3 kartu ringkasan atas, grafik batang, & diagram donat."""
        k = self.kanvas
        k.create_rectangle(0, 0, 700, 55, fill=KAYU, outline="")
        self.__teks(350, 28, "STATISTIK PANEN KEBUN", 16, KREM)

        # --- 3 Kartu Ringkasan Atas (Total Panen, Jenis Tanaman, Paling Sering) ---
        total = sum(self.__data.values())
        favorit = max(self.__data, key=self.__data.get) if total else "-"
        kartu = [("TOTAL PANEN", total), ("JENIS TANAMAN", len(self.__data)),
                 ("PALING SERING", favorit)]
        for n, (judul, isi) in enumerate(kartu):
            x = 20 + n * 224
            self.__kotak(x, 70, x + 212, 135)
            self.__teks(x + 106, 88, judul, 9, "#a9713f")
            self.__teks(x + 106, 114, isi, 17)

        # --- Wadah Grafik Kiri & Kanan ---
        self.__kotak(20, 150, 430, 450)
        self.__kotak(445, 150, 680, 450)
        self.__teks(225, 170, "Hasil per Tanaman", 11)
        self.__teks(562, 170, "Persentase per Jenis", 11)
        if not total:
            self.__teks(225, 300, "Belum ada panen 🌱", 12)
            self.__teks(562, 300, "Belum ada data", 12)
            return
        self.__grafik_batang()
        self.__diagram_donat(total)

    def __grafik_batang(self):
        """Menggambar diagram batang jumlah panen untuk masing-masing dari 6 tanaman."""
        k = self.kanvas
        puncak = math.ceil(max(self.__data.values()) / 4) * 4
        for n in range(5):                       # garis bantu horizontal dan angka sumbu Y
            y = 405 - n * 50
            k.create_line(60, y, 415, y, fill="#eeeeee")
            self.__teks(42, y, puncak * n // 4, 9, "#888888", "normal")
        for i, (nama, (_, warna)) in enumerate(TANAMAN.items()):
            x = 68 + i * 58
            jumlah = self.__data.get(nama, 0)
            atas = 405 - 200 * jumlah / puncak
            k.create_rectangle(x, atas, x + 38, 405, fill=warna, outline="")
            self.__teks(x + 19, atas - 10, jumlah, 10)
            self.__teks(x + 19, 420, nama, 8)

    def __diagram_donat(self, total):
        """Menggambar diagram donat proporsi panen berdasarkan jenis (Sayuran/Buah/Bunga)."""
        k = self.kanvas
        per_jenis = dict.fromkeys(WARNA_JENIS, 0)
        for nama, jumlah in self.__data.items():
            per_jenis[TANAMAN[nama][0]] += jumlah
        awal = 90
        for n, (jenis, jumlah) in enumerate(per_jenis.items()):
            sudut = 360 * jumlah / total
            if jumlah:
                # 359.9 dipakai karena busur penuh 360 derajat tidak tergambar di Tkinter
                k.create_arc(492, 192, 632, 332, start=awal, outline="white",
                             extent=-min(sudut, 359.9), fill=WARNA_JENIS[jenis])
            awal -= sudut
            y = 360 + n * 28                     # legenda keterangan warna di bawah donat
            k.create_rectangle(480, y - 7, 494, y + 7,
                               fill=WARNA_JENIS[jenis], outline="")
            self.__teks(575, y, f"{jenis}: {jumlah} ({jumlah * 100 / total:.0f}%)")
        # Lingkaran putih tengah untuk membentuk efek lubang donat
        k.create_oval(527, 227, 597, 297, fill="white", outline="")
        self.__teks(562, 262, total, 18)