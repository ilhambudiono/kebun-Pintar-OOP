"""
=============================================================================
FILE: beranda.py
PERAN: Halaman pembuka aplikasi (Menu Utama, Pengaturan Audio, Cara Main,
       dan Tentang Aplikasi) serta penghubung menuju layar permainan.
PILAR PBO UTAMA:
  1. [INHERITANCE]   : Class KebunGUIAkhir mewarisi KebunGUICantik (tema.py),
                       sehingga rantai pewarisan GUI lengkap:
                       KebunGUI -> KebunGUICantik -> KebunGUIAkhir.
  2. [POLYMORPHISM]  : KebunGUIAkhir meng-override method tombol() agar
                       menggunakan tombol kapsul 3D TombolKeren.
  3. [COMPOSITION]   : Beranda memiliki objek Musik, Suara, dan daftar
                       komponen TombolKeren.
  4. [ENCAPSULATION] : State halaman (__halaman), status audio (__musik_on,
                       __efek_on), & ilustrasi kanvas dibuat private.
=============================================================================
"""
import ctypes
import math
import os
import tkinter as tk
from tema import KebunGUICantik, ubah_terang, KAYU, KAYU_MUDA, KAYU_GELAP, KREM
from musik import Musik
from suara import Suara

KULIT = "#f1c27d"


# =============================================================================
# TOMBOL KUSTOM BERANDA — [INHERITANCE] dari tk.Canvas & [ENCAPSULATION]
# =============================================================================
class TombolKeren(tk.Canvas):
    """Tombol kapsul 3D mengilap dengan lencana ikon & panah hover."""

    def __init__(self, induk, teks, warna, aksi, tinggi=46, lebar=226):
        super().__init__(induk, width=lebar, height=tinggi, bg=KAYU,
                         highlightthickness=0, cursor="hand2")
        # [ENCAPSULATION] State visual tombol disembunyikan sebagai atribut private
        self.__teks, self.__warna, self.__aksi = teks, warna, aksi
        self.__tinggi, self.__lebar = tinggi, lebar
        self.__sorot, self.__turun = False, 0
        self.bind("<Enter>", lambda e: self.__atur(True, 0))
        self.bind("<Leave>", lambda e: self.__atur(False, 0))
        self.bind("<ButtonPress-1>", lambda e: self.__atur(True, 3))
        self.bind("<ButtonRelease-1>", self.__lepas)
        self.__gambar()

    def __kapsul(self, x1, y1, x2, y2, warna):
        """Menggambar bentuk kapsul (persegi panjang berujung setengah lingkaran)."""
        d = max(4, y2 - y1)
        self.create_oval(x1, y1, x1 + d, y2, fill=warna, outline="")
        self.create_oval(x2 - d, y1, x2, y2, fill=warna, outline="")
        self.create_rectangle(x1 + d / 2, y1, x2 - d / 2, y2 + 1, fill=warna, outline="")

    def __gambar(self):
        """Merender tampilan tombol kapsul 3D beserta efek hover & kilap."""
        self.delete("all")
        w = ubah_terang(self.__warna, 1.15) if self.__sorot else self.__warna
        t, lh, lw = self.__turun, self.__tinggi, self.__lebar
        ikon, label = self.__teks.split(" ", 1)

        # Bayangan bawah tebal & bingkai luar (emas menyala saat hover)
        self.__kapsul(3, 8, lw - 3, lh - 1, ubah_terang(self.__warna, 0.42))
        self.__kapsul(3, 2 + t, lw - 3, lh - 6 + t, "#ffd32a" if self.__sorot else "#e8dcc4")
        # Badan kapsul utama & kilap atas
        self.__kapsul(6, 5 + t, lw - 6, lh - 9 + t, w)
        d_ikon = lh - 17
        self.__kapsul(11 + d_ikon, 7 + t, lw - 18, 15 + t, ubah_terang(w, 1.2))
        # Lencana lingkaran putih untuk ikon
        self.create_oval(9, 6 + t, 9 + d_ikon, 6 + t + d_ikon, fill="white", outline="")
        cy = 6 + t + d_ikon / 2
        self.create_text(9 + d_ikon / 2, cy, text=ikon, fill=self.__warna,
                         font=("Segoe UI Emoji", 10))
        # Teks label tombol & indikator panah kanan
        self.create_text((10 + d_ikon + lw - 14) / 2, cy, text=label, fill="white",
                         font=("Segoe UI", 10, "bold"))
        panah_x = lw - (15 if self.__sorot else 18)
        self.create_text(panah_x, cy - 1, text="›",
                         fill="#ffd32a" if self.__sorot else ubah_terang(w, 1.35),
                         font=("Segoe UI", 14, "bold"))

    def __atur(self, sorot, turun):
        self.__sorot, self.__turun = sorot, turun
        self.__gambar()

    def __lepas(self, e):
        self.__atur(True, 0)
        self.__aksi()

    def ubah_teks(self, teks):
        """Memperbarui teks label tombol."""
        self.__teks = teks
        self.__gambar()


# =============================================================================
# SUBKELAS GUI FINAL — [INHERITANCE] & [POLYMORPHISM]
# =============================================================================
class KebunGUIAkhir(KebunGUICantik):     # [INHERITANCE] Turunan ke-3 dari KebunGUI
    """Menyatukan tampilan tema KebunGUICantik dengan gaya tombol TombolKeren."""

    def tombol(self, induk, teks, warna, aksi):
        """[POLYMORPHISM] Override: memakai tombol gaya baru (TombolKeren)."""
        b = TombolKeren(induk, teks, warna, aksi, lebar=204)
        b.pack(side="top", pady=2)
        return b


# =============================================================================
# HALAMAN BERANDA UTAMA — [INHERITANCE] dari tk.Canvas & [COMPOSITION]
# =============================================================================
class Beranda(tk.Canvas):
    """Menampilkan menu utama, pengaturan audio, cara main, & profil kelompok."""

    def __init__(self, root):
        super().__init__(root, bg="#8fd3ff", highlightthickness=0)
        self.pack(fill="both", expand=True)
        # [COMPOSITION] & [ENCAPSULATION] Memiliki objek Musik, Suara, & state halaman
        self.__musik, self.__suara = Musik(), Suara()
        self.__musik_on, self.__efek_on = True, True
        self.__halaman = "menu"              # pilihan: menu / atur / cara / tentang
        self.__frame, self.__jadwal = 0, None
        self.__logo_img = self.__muat_logo_unesa(40)
        self.__logo_kecil = self.__muat_logo_unesa(38)

        # Daftar tombol navigasi menu utama
        self.__menu = [
            TombolKeren(self, "▶ Mulai Main", "#27ae60", self.__mulai, tinggi=41),
            TombolKeren(self, "⚙ Pengaturan", "#8854d0", lambda: self.__buka("atur"), tinggi=41),
            TombolKeren(self, "❓ Cara Main", "#2e86de", lambda: self.__buka("cara"), tinggi=41),
            TombolKeren(self, "ℹ Tentang", "#e67e22", lambda: self.__buka("tentang"), tinggi=41),
            TombolKeren(self, "✖ Keluar", "#b33939", root.destroy, tinggi=41)]
        self.__btn_musik = TombolKeren(self, "🎵 Musik: ON", "#b153c9", self.__atur_musik)
        self.__btn_efek = TombolKeren(self, "🔊 Efek: ON", "#e67e22", self.__atur_efek)
        self.__btn_kembali = TombolKeren(self, "↩ Kembali", "#576574",
                                         lambda: self.__buka("menu"), tinggi=38)
        self.__volume = tk.Scale(self, from_=0, to=100, orient="horizontal", length=260,
                                 bg=KAYU, fg=KREM, troughcolor=KREM, bd=0,
                                 highlightthickness=0, activebackground="#ffd32a",
                                 command=self.__atur_volume)
        self.__volume.set(60)
        self.bind("<Configure>", lambda e: self.__gambar())
        self.__animasi()

    def __muat_logo_unesa(self, target_px):
        """Memuat logo_unesa.png dan mengecilkannya secara proporsional ke target_px."""
        base = os.path.dirname(os.path.abspath(__file__))
        for nama in ("logo_unesa.png", "logo_unesa.gif"):
            path = os.path.join(base, nama)
            if os.path.exists(path):
                try:
                    img = tk.PhotoImage(file=path)
                    sisi_terbesar = max(img.width(), img.height())
                    faktor = max(1, round(sisi_terbesar / target_px))
                    return img.subsample(faktor, faktor)
                except tk.TclError:
                    pass
        return None

    # =========================================================================
    # AKSI NAVIGASI & PENGATURAN AUDIO
    # =========================================================================
    def __buka(self, halaman):
        """Berpindah antar sub-halaman pada papan beranda."""
        self.__suara.putar("tanam")
        self.__halaman = halaman
        self.__gambar()

    def __atur_musik(self):
        """Menyalakan atau mematikan musik latar di halaman beranda."""
        self.__musik_on = not self.__musik_on
        self.__musik.ganti_aktif()
        self.__btn_musik.ubah_teks("🎵 Musik: " + ("ON" if self.__musik_on else "OFF"))

    def __atur_efek(self):
        """Menyalakan atau mematikan efek suara di halaman beranda."""
        self.__efek_on = self.__suara.ganti_aktif()
        self.__btn_efek.ubah_teks("🔊 Efek: " + ("ON" if self.__efek_on else "OFF"))
        self.__suara.putar("panen")

    def __atur_volume(self, nilai):
        """Mengatur volume musik latar Windows (skala MCI 0-1000)."""
        if hasattr(ctypes, "windll"):
            ctypes.windll.winmm.mciSendStringW(
                f"setaudio bgm volume to {int(float(nilai)) * 10}", None, 0, None)

    def __mulai(self):
        """Menutup layar Beranda dan meluncurkan permainan utama (KebunGUIAkhir)."""
        root, musik_on, efek_on = self.master, self.__musik_on, self.__efek_on
        self.destroy()
        game = KebunGUIAkhir(root)
        if not musik_on:
            game.atur_musik()
        if not efek_on:
            game.atur_suara()

    # =========================================================================
    # HELPER MENGGAMBAR VEKTOR PADA KANVAS
    # =========================================================================
    def __bulat(self, x, y, r, warna, tag=""):
        self.create_oval(x - r, y - r, x + r, y + r, fill=warna, outline="", tags=tag)

    def __garis(self, titik, warna, tebal, tag=""):
        self.create_line(*titik, fill=warna, width=tebal, capstyle="round", tags=tag)

    def __kotak(self, x1, y1, x2, y2, warna, tag=""):
        self.create_rectangle(x1, y1, x2, y2, fill=warna, outline="", tags=tag)

    def __bentuk(self, titik, warna, tag=""):
        self.create_polygon(*titik, fill=warna, outline="", tags=tag)

    def __membulat(self, x1, y1, x2, y2, warna, r=28, tag="panel"):
        titik = (x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
                 x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1)
        self.create_polygon(titik, smooth=True, fill=warna, tags=tag)

    def __teks(self, x, y, isi, ukuran, warna=KREM, tag="", lebar=None, gaya="bold"):
        opsi = {"width": lebar} if lebar else {}
        self.create_text(x, y, text=isi, fill=warna, tags=tag, justify="center",
                         font=("Segoe UI", ukuran, gaya), **opsi)

    def __gambar_logo_unesa(self, x, y, besar=True):
        """Menampilkan logo_unesa.png proporsional di dalam lencana bulat emas-putih."""
        r_emas, r_putih = (24, 21) if besar else (23, 20)
        img = self.__logo_img if besar else self.__logo_kecil
        self.__bulat(x, y, r_emas, "#ffd32a")
        self.__bulat(x, y, r_putih, "white")
        if img:
            self.create_image(x, y, image=img)
            return
        # Fallback gambar vektor perisai jika file logo_unesa.png tidak ditemukan
        s = 1.1 if besar else 1.05
        self.__bentuk((x - 13 * s, y - 14 * s, x + 13 * s, y - 14 * s,
                       x + 12 * s, y + 4 * s, x, y + 16 * s,
                       x - 12 * s, y + 4 * s), "#003399")
        for dx, dy in [(-4, -1), (4, -1), (0, -5), (0, 3)]:
            self.__bulat(x + dx * s, y + dy * s, 3 * s, "#ffd32a")
        self.__bulat(x, y - 1 * s, 2 * s, "#e74c3c")

    # =========================================================================
    # ILUSTRASI KARAKTER PAK TANI & KEBUN BUNGA MATAHARI
    # =========================================================================
    def __pak_tani(self, x, y):
        """Menggambar maskot Pak Tani dengan keranjang panen, cangkul, & balon kata."""
        t = "tani"
        self.create_oval(x - 104, y - 14, x + 110, y + 16, fill="#589a3e", outline="", tags=t)

        for s in (-1, 1):
            self.__garis((x + s * 20, y - 90, x + s * 22, y - 16), "#2c5aa0", 28, t)
            self.__kotak(x + s * 22 - 14, y - 24, x + s * 22 + 14, y - 14, "#4b7bec", t)
            self.create_oval(x + s * 2, y - 20, x + s * 52, y + 5,
                             fill="#3d2414", outline="", tags=t)
            self.create_oval(x + s * 6, y - 18, x + s * 46, y - 6,
                             fill="#5c3a21", outline="", tags=t)

        self.create_oval(x - 52, y - 182, x + 52, y - 80, fill="#d64541", outline="", tags=t)
        for gx in (-28, 0, 28):
            self.__garis((x + gx, y - 172, x + gx, y - 115), "#b33939", 3, t)
        self.create_arc(x - 42, y - 170, x + 42, y - 70, start=180, extent=180,
                        fill="#3b6fc4", outline="", tags=t)
        self.__kotak(x - 31, y - 147, x + 31, y - 114, "#3b6fc4", t)
        self.__kotak(x - 17, y - 135, x + 17, y - 117, "#2c5aa0", t)
        self.__garis((x - 17, y - 135, x + 17, y - 135), "#70a1ff", 2, t)
        for s in (-1, 1):
            self.__garis((x + s * 26, y - 145, x + s * 32, y - 174), "#3b6fc4", 9, t)
            self.__bulat(x + s * 23, y - 138, 4, "#ffd32a", t)

        self.__kotak(x - 11, y - 174, x + 11, y - 160, "#e0ac69", t)
        self.__bentuk((x - 24, y - 166, x + 24, y - 166, x, y - 150), "#e74c3c", t)
        self.__bulat(x, y - 162, 6, "#c0392b", t)

        self.__garis((x + 78, y - 230, x + 78, y - 8), "#8d5a34", 9, t)
        self.__bentuk((x + 60, y - 14, x + 114, y - 14, x + 108, y + 4,
                       x + 64, y + 4), "#7f8c8d", t)
        self.__bentuk((x + 62, y - 1, x + 110, y - 1, x + 108, y + 4,
                       x + 64, y + 4), "#bdc3c7", t)

        self.__garis((x - 42, y - 155, x - 74, y - 108), "#d64541", 22, t)
        self.__garis((x + 42, y - 155, x + 76, y - 126), "#d64541", 22, t)
        for dx, warna in [(-95, "#e74c3c"), (-76, "#27ae60"), (-57, "#ff8c1a"),
                          (-85, "#ffd32a"), (-66, "#e84363")]:
            self.__bulat(x + dx, y - 86, 13, warna, t)
        self.__bentuk((x - 114, y - 82, x - 38, y - 82, x - 48, y - 44,
                       x - 104, y - 44), "#b97a3c", t)
        self.__garis((x - 110, y - 70, x - 42, y - 70), "#8d5a34", 3, t)
        self.__garis((x - 107, y - 58, x - 45, y - 58), "#8d5a34", 3, t)
        self.__bulat(x - 76, y - 105, 11, KULIT, t)
        self.__bulat(x + 78, y - 126, 11, KULIT, t)

        for s in (-1, 1):
            self.__bulat(x + s * 31, y - 207, 11, "#3d2414", t)
        self.__bulat(x, y - 201, 36, KULIT, t)
        self.create_arc(x - 28, y - 216, x + 28, y - 163, start=205, extent=130,
                        style="arc", width=2, outline="#8d5a34", tags=t)
        for s in (-1, 1):
            self.__garis((x + s * 7, y - 213, x + s * 20, y - 214), "#3d2414", 3, t)
            self.__bulat(x + s * 13, y - 203, 5, "#2d1b0e", t)
            self.__bulat(x + s * 11, y - 205, 2, "white", t)
            self.__bulat(x + s * 22, y - 189, 6, "#ee9a7a", t)
        self.create_arc(x - 15, y - 205, x + 15, y - 177, start=200, extent=140,
                        style="arc", width=3, outline="#7a3b1d", tags=t)

        self.__bentuk((x - 76, y - 218, x, y - 284, x + 76, y - 218), "#e1b866", t)
        self.__bentuk((x - 38, y - 251, x, y - 284, x + 38, y - 251), "#ecc878", t)
        for gx in (-44, -22, 0, 22, 44):
            self.__garis((x, y - 282, x + gx, y - 220), "#cfa24c", 2, t)
        self.__garis((x - 42, y - 234, x + 42, y - 234), "#d64541", 5, t)
        self.__garis((x - 74, y - 218, x + 74, y - 218), "#b98d3e", 5, t)

        self.__bentuk((x - 10, y - 304, x + 10, y - 304, x, y - 288), KAYU, t)
        self.create_oval(x - 106, y - 354, x + 106, y - 300, fill="white",
                         outline=KAYU, width=3, tags=t)
        self.__bentuk((x - 7, y - 303, x + 7, y - 303, x, y - 291), "white", t)
        self.__teks(x, y - 327, "Ayo berkebun!", 12, KAYU, t)

    def __kebun_bunga(self, x, y):
        """Menggambar taman tiga bunga matahari di sisi kanan layar beranda."""
        self.create_oval(x - 150, y - 34, x + 150, y + 20, fill="#689f38", outline="")
        self.create_oval(x - 140, y - 28, x + 140, y + 16, fill="#8d5a34", outline="")
        for dx, tinggi in [(-82, 175), (0, 240), (82, 145)]:
            cx, cy = x + dx, y - tinggi
            self.__garis((cx, y - 10, cx, cy), "#27ae60", 8)
            for s in (-1, 1):
                self.create_oval(cx, y - tinggi / 2 - 12, cx + s * 42,
                                 y - tinggi / 2 + 10, fill="#2ecc40", outline="")
            for n in range(12):
                a = n * math.pi / 6
                self.__bulat(cx + math.cos(a) * 30, cy + math.sin(a) * 30, 12,
                             "#f39c12", "bunga")
                self.__bulat(cx + math.cos(a) * 26, cy + math.sin(a) * 26, 11,
                             "#ffd32a", "bunga")
            self.__bulat(cx, cy, 22, "#5c3a21", "bunga")
            self.__bulat(cx, cy, 17, "#7a4b29", "bunga")
            for bx, by in [(-7, -5), (7, -5), (0, 3), (-6, 8), (6, 8)]:
                self.__bulat(cx + bx, cy + by, 2, "#d49b63", "bunga")

    # =========================================================================
    # SUB-HALAMAN PAPAN TENGAH: CARA MAIN & TENTANG APLIKASI
    # =========================================================================
    def __gambar_cara_main(self, cx, cy):
        """Merender panduan 4 langkah bermain serta kartu Harus & Jangan Dilakukan."""
        self.__membulat(cx - 165, cy - 164, cx + 165, cy - 134, KAYU_MUDA, r=14)
        self.__teks(cx, cy - 149, "❓  PANDUAN & ATURAN MAIN", 11, KREM)

        langkah = [
            ("1", "#27ae60", "Pilih & Tanam", "Pilih benih di kiri, klik petak kosong"),
            ("2", "#2e86de", "Siram Rutin", "Klik tanaman lalu tekan Siram"),
            ("3", "#8854d0", "Lanjut Hari", "Majukan hari & pantau cuaca"),
            ("4", "#d49b28", "Panen Hasil", "Panen saat status Siap Panen"),
        ]
        for n, (no, warna, judul, ket) in enumerate(langkah):
            kol, bar = n % 2, n // 2
            kx1 = cx - 242 + kol * 246
            kx2 = kx1 + 238
            ky1 = cy - 124 + bar * 52
            ky2 = ky1 + 45
            self.__membulat(kx1, ky1, kx2, ky2, KREM, r=14)
            self.__bulat(kx1 + 22, (ky1 + ky2) / 2, 14, warna)
            self.__teks(kx1 + 22, (ky1 + ky2) / 2, no, 10, "white")
            self.create_text(kx1 + 44, ky1 + 14, anchor="w", text=judul,
                             fill=KAYU_GELAP, font=("Segoe UI", 9, "bold"))
            self.create_text(kx1 + 44, ky1 + 31, anchor="w", text=ket,
                             fill=KAYU, font=("Segoe UI", 8))

        self.__membulat(cx - 242, cy - 10, cx - 4, cy + 166, "#e8f8f0", r=18)
        self.__membulat(cx - 234, cy - 2, cx - 12, cy + 26, "#27ae60", r=12)
        self.__teks(cx - 123, cy + 12, "✔  HARUS DILAKUKAN", 9, "white")
        harus = [
            "• Cek air minimum tiap benih",
            "• Siram buah saat Kemarau",
            "• Panen tepat saat matang",
            "• Cek Statistik & Ekspor CSV",
        ]
        for i, poin in enumerate(harus):
            self.create_text(cx - 228, cy + 44 + i * 28, anchor="w", text=poin,
                             fill="#145a32", font=("Segoe UI", 8, "bold"))

        self.__membulat(cx + 4, cy - 10, cx + 242, cy + 166, "#fdedec", r=18)
        self.__membulat(cx + 12, cy - 2, cx + 234, cy + 26, "#c0392b", r=12)
        self.__teks(cx + 123, cy + 12, "✖  JANGAN DILAKUKAN", 9, "white")
        jangan = [
            "• Biarkan air di bawah batas",
            "• Siram/panen tanpa pilih petak",
            "• Panen tanaman belum matang",
            "• Abaikan peringatan cuaca",
        ]
        for i, poin in enumerate(jangan):
            self.create_text(cx + 18, cy + 44 + i * 28, anchor="w", text=poin,
                             fill="#78281f", font=("Segoe UI", 8, "bold"))

        self.create_window(cx, cy + 212, window=self.__btn_kembali)

    def __gambar_tentang(self, cx, cy):
        """Merender deskripsi aplikasi, 4 pilar PBO, logo UNESA, & anggota Kelompok 8."""
        self.__membulat(cx - 165, cy - 164, cx + 165, cy - 136, KAYU_MUDA, r=14)
        self.__teks(cx, cy - 150, "ℹ  TENTANG APLIKASI", 11, KREM)

        # Kartu Deskripsi Utama
        self.__membulat(cx - 242, cy - 128, cx + 242, cy - 64, KREM, r=15)
        self.__teks(cx, cy - 114, "🌱 Simulasi Kebun Edukatif Berbasis PBO", 10, KAYU_GELAP)
        self.__teks(cx, cy - 86,
                    "Kelola 12 petak lahan pertanian, rawat Sayuran, Buah, dan Bunga,\n"
                    "serta hadapi cuaca dinamis (Cerah, Hujan, Kemarau) lengkap dengan\n"
                    "grafik statistik panen, audio prosedural, dan ekspor laporan CSV.",
                    8, KAYU, lebar=455, gaya="normal")

        # 4 Lencana Pilar PBO (Grid 2x2)
        pilar = [
            ("🔒", "#2e86de", "Encapsulation", "Atribut private & validasi air"),
            ("🧬", "#27ae60", "Inheritance", "Turunan Tanaman & KebunGUI"),
            ("🎭", "#8854d0", "Polymorphism", "Override tumbuh() & get_info()"),
            ("🧩", "#d35400", "Composition", "Kebun memiliki objek Cuaca"),
        ]
        for n, (ikon, warna, judul, ket) in enumerate(pilar):
            kol, bar = n % 2, n // 2
            kx1 = cx - 242 + kol * 246
            kx2 = kx1 + 238
            ky1 = cy - 56 + bar * 40
            ky2 = ky1 + 35
            self.__membulat(kx1, ky1, kx2, ky2, "#fff3b0", r=12)
            self.__bulat(kx1 + 19, (ky1 + ky2) / 2, 11, warna)
            self.__teks(kx1 + 19, (ky1 + ky2) / 2, ikon, 9, "white")
            self.create_text(kx1 + 37, ky1 + 11, anchor="w", text=judul,
                             fill=KAYU_GELAP, font=("Segoe UI", 9, "bold"))
            self.create_text(kx1 + 37, ky1 + 25, anchor="w", text=ket,
                             fill=KAYU, font=("Segoe UI", 8))

        # Kartu Tim Pengembang Kelompok 8 + Logo UNESA + Nama Anggota 2 Baris
        self.__membulat(cx - 242, cy + 32, cx + 242, cy + 194, KAYU_GELAP, r=18)
        self.__gambar_logo_unesa(cx, cy + 50, besar=True)
        self.__teks(cx, cy + 84, "👥 TIM PENGEMBANG — KELOMPOK 8", 9, "#ffd32a")

        # Baris 1: Muhammad Amir Pasya (kiri) & Ilham Budiono (kanan)
        baris1 = [
            (-115, "MA", "#27ae60", "Muhammad Amir Pasya"),
            (115, "IB", "#2e86de", "Ilham Budiono"),
        ]
        for dx, inisial, warna, nama in baris1:
            px = cx + dx
            lebar_teks = len(nama) * 5.6
            mulai_x = px - (26 + lebar_teks) / 2
            self.__bulat(mulai_x + 11, cy + 109, 11, warna)
            self.__teks(mulai_x + 11, cy + 109, inisial, 8, "white")
            self.create_text(mulai_x + 27, cy + 109, anchor="w", text=nama,
                             fill=KREM, font=("Segoe UI", 9, "bold"))

        # Baris 2: Rizky Caecar Ramadhana (tengah)
        nama3 = "Rizky Caecar Ramadhana"
        mulai_x3 = cx - (26 + len(nama3) * 5.6) / 2
        self.__bulat(mulai_x3 + 11, cy + 137, 11, "#e67e22")
        self.__teks(mulai_x3 + 11, cy + 137, "RC", 8, "white")
        self.create_text(mulai_x3 + 27, cy + 137, anchor="w", text=nama3,
                         fill=KREM, font=("Segoe UI", 9, "bold"))

        self.__garis((cx - 210, cy + 157, cx + 210, cy + 157), "#5c3a21", 1)
        self.__teks(cx, cy + 175,
                    "D4 Manajemen Informatika  •  Universitas Negeri Surabaya",
                    8, "#ffd32a")

        self.create_window(cx, cy + 221, window=self.__btn_kembali)

    # =========================================================================
    # RENDER LATAR BELAKANG & KONTEN HALAMAN UTAMA BERANDA
    # =========================================================================
    def __gambar(self):
        """Merender pemandangan beranda dan papan kayu sesuai halaman aktif."""
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        cx, cy = w / 2, h / 2

        # Awan lembut di lapisan langit paling belakang
        for x, y in [(90, 80), (310, 145), (w - 360, 70)]:
            for dx, dy, r in [(0, 0, 28), (32, -12, 36), (68, 0, 28)]:
                self.__bulat(x + dx, y + dy, r, "white", "awan")

        # Matahari bersinar di kanan atas
        mx, my = w - 110, 95
        for n in range(12):
            a = n * math.pi / 6
            self.__garis((mx + math.cos(a) * 58, my + math.sin(a) * 58,
                          mx + math.cos(a) * 82, my + math.sin(a) * 82),
                         "#ffeaa7", 5, "sinar")
        self.__bulat(mx, my, 66, "#ffeb99")
        self.__bulat(mx, my, 50, "#ffdd33")

        # Pegunungan jauh
        self.__bentuk((0, h * 0.65, w * 0.22, h * 0.42, w * 0.48, h * 0.65), "#74b9ff")
        self.__bentuk((w * 0.52, h * 0.65, w * 0.78, h * 0.40, w, h * 0.65), "#81ecec")

        # Bukit hijau bertingkat & padang rumput
        for x1, x2, warna in [(-250, w * 0.62, "#8cc96a"), (w * 0.38, w + 250, "#7bbd5a")]:
            self.create_oval(x1, h * 0.54, x2, h * 1.05, fill=warna, outline="")
        self.__kotak(0, h * 0.74, w, h, "#6ab04c")

        # Pagar kayu kebun di sepanjang garis rumput
        py = h * 0.74
        self.__kotak(0, py - 14, w, py - 8, KAYU_MUDA)
        for px in range(10, max(w, 1), 36):
            self.__bentuk((px, py + 4, px, py - 22, px + 7, py - 29,
                           px + 14, py - 22, px + 14, py + 4), KAYU_MUDA)

        # Bunga-bunga liar kecil di padang rumput
        for n in range(50):
            x, y = (n * 137) % max(w, 1), h * 0.78 + (n * 53) % max(int(h * 0.2), 1)
            self.__bulat(x, y, 6, ("#ffffff", "#ffd32a", "#ff9ff3")[n % 3])
            self.__bulat(x, y, 2, "#e67e22")

        # Pak Tani & Kebun Bunga di kiri-kanan papan menu
        sisi = max(130, (cx - 285) / 2)
        self.__pak_tani(sisi, h * 0.91)
        self.__kebun_bunga(w - sisi, h * 0.91)

        # Papan Menu Utama Berbingkai Kayu Ganda + Paku Sudut + Garis Serat
        self.__membulat(cx - 262, cy - 252, cx + 286, cy + 286, "#4f8a39")
        self.__membulat(cx - 278, cy - 268, cx + 278, cy + 278, KAYU_GELAP)
        self.__membulat(cx - 272, cy - 262, cx + 272, cy + 272, KAYU_MUDA)
        self.__membulat(cx - 258, cy - 248, cx + 258, cy + 258, KAYU)

        for gy in range(int(cy - 140), int(cy + 185), 42):
            self.__garis((cx - 246, gy, cx + 246, gy), "#51321c", 2, "panel")

        for px, py_paku in [(cx - 252, cy - 242), (cx + 252, cy - 242),
                            (cx - 252, cy + 252), (cx + 252, cy + 252)]:
            self.__bulat(px, py_paku, 6, "#ffd32a", "panel")
            self.__bulat(px, py_paku, 2, KAYU_GELAP, "panel")

        # Pita judul atas
        self.__membulat(cx - 210, cy - 234, cx + 210, cy - 178, KAYU_GELAP, r=22)
        self.__teks(cx + 2, cy - 204, "✿  KEBUN PINTAR  ✿", 21, "#2d1b0e", "judul")
        self.__teks(cx, cy - 206, "✿  KEBUN PINTAR  ✿", 21, "#ffd32a", "judul")

        if self.__halaman == "menu":
            self.__teks(cx, cy - 160, "Tanam, siram, lalu panen!", 11, KREM)
            for n, tombol in enumerate(self.__menu):
                self.create_window(cx, cy - 122 + n * 47, window=tombol)

            # Kartu Identitas Bawah Rata Tengah dengan Emblem Logo UNESA
            self.__membulat(cx - 232, cy + 154, cx + 232, cy + 236, KAYU_GELAP, r=18)
            self.__gambar_logo_unesa(cx, cy + 156, besar=False)
            self.__teks(cx, cy + 194, "KELOMPOK 8  •  UAS PBO  •  UNESA", 9, "#ffd32a")
            self.__teks(cx, cy + 216,
                        "Muhammad Amir Pasya  •  Ilham Budiono  •  Rizky Caecar R.",
                        8, KREM)

        elif self.__halaman == "atur":
            self.__membulat(cx - 165, cy - 164, cx + 165, cy - 134, KAYU_MUDA, r=14)
            self.__teks(cx, cy - 149, "⚙  PENGATURAN AUDIO", 11, KREM)
            self.create_window(cx, cy - 82, window=self.__btn_musik)
            self.__teks(cx, cy - 25, "Volume Musik Latar", 11)
            self.create_window(cx, cy + 20, window=self.__volume)
            self.create_window(cx, cy + 92, window=self.__btn_efek)
            self.create_window(cx, cy + 212, window=self.__btn_kembali)

        elif self.__halaman == "cara":
            self.__gambar_cara_main(cx, cy)

        else:
            self.__gambar_tentang(cx, cy)

    # =========================================================================
    # LOOP ANIMASI BERANDA (AWAN, KELOPAK TERBANG, KUPU-KUPU)
    # =========================================================================
    def __animasi(self):
        """Menggerakkan awan, kupu-kupu, kelopak jatuh, dan karakter Pak Tani."""
        self.__frame += 1
        f, w, h = self.__frame, self.winfo_width(), self.winfo_height()
        for item in self.find_withtag("awan"):
            self.move(item, 1, 0)
            if self.coords(item)[0] > w:
                self.move(item, -w - 110, 0)
        if f % 10 == 0:
            arah = 1 if f % 20 == 0 else -1
            self.move("judul", 0, 3 * arah)
            self.move("tani", 0, 3 * arah)
            self.move("bunga", 3 * arah, 0)
        self.delete("terbang")
        for n in range(14):
            x = (n * 173 + math.sin(f * 0.05 + n) * 40) % max(w, 1)
            y = (n * 97 + f * 2) % max(h, 1)
            self.create_oval(x, y, x + 10, y + 7, outline="", tags="terbang",
                             fill=("#ff9ff3", "#ffffff", "#ffd32a")[n % 3])
        for n, warna in enumerate(["#ff7aa2", "#a55eea"]):
            x = (f * (2 + n) + n * 500) % (w + 80) - 40
            y = h * (0.25 + 0.4 * n) + math.sin(f * 0.1 + n) * 40
            lebar = 6 + abs(math.sin(f * 0.5)) * 12
            for s in (-1, 1):
                self.create_oval(x, y - 14, x + s * lebar, y + 6, fill=warna,
                                 outline="", tags="terbang")
            self.__garis((x, y - 12, x, y + 8), "#2d1b0e", 3, "terbang")
        if self.find_withtag("panel"):
            self.tag_lower("terbang", "panel")
        if self.find_withtag("tani"):
            self.tag_lower("terbang", "tani")
        self.__jadwal = self.after(50, self.__animasi)

    def destroy(self):
        """Membatalkan jadwal animasi sebelum widget Beranda dihancurkan."""
        if self.__jadwal:
            self.after_cancel(self.__jadwal)
            self.__jadwal = None
        super().destroy()