"""
=============================================================================
FILE: tema.py
PERAN: Lapisan tema visual kayu, ikon benih, panel cuaca, dan tombol 3D.
PILAR PBO UTAMA:
  1. [INHERITANCE]   : Class KebunGUICantik mewarisi seluruh logika game dari
                       KebunGUI (gui.py), lalu mempercantik tampilannya.
  2. [POLYMORPHISM]  : Meng-override method klik(), siram(), panen(), lanjut(),
                       tombol(), statistik(), gambar_langit(), dan sesuaikan().
  3. [COMPOSITION]   : Memiliki objek HalamanStatistik, Musik, TombolBulat,
                       dan TombolMini sebagai komponen antarmuka.
  4. [ENCAPSULATION] : Komponen tombol kustom (TombolBulat & TombolMini)
                       menyembunyikan state visual (__sorot, __turun, __aktif).
=============================================================================
"""
import math
import tkinter as tk
from gui import KebunGUI, PILIHAN, LANGIT
from statistik import HalamanStatistik
from musik import Musik

# Palet warna tema kayu & krem aplikasi
KAYU, KAYU_MUDA, KAYU_GELAP, KREM = "#5c3a21", "#a9713f", "#3e2513", "#fff8e1"
IKON_CUACA = {"Cerah": "☀", "Hujan": "🌧", "Kemarau": "🔥"}
WARNA_JENIS = {"Semua": "#d49b63", "Sayuran": "#27ae60", "Buah": "#e74c3c", "Bunga": "#8e44ad"}

# Mapping cuaca -> (warna kartu, warna pita, judul, pengaruh ke tanaman, saran)
KETERANGAN = {
    "Cerah": ("#fff3b0", "#b7791f", "☀  CUACA CERAH  •  Pertumbuhan +2 / hari",
              "Perubahan Air:   Sayuran -15%   •   Buah -20%   •   Bunga -8%",
              "💡 Cuaca cerah optimal! Tanaman buah akan bertambah tingkat manisnya."),
    "Hujan": ("#cfe6ff", "#2b6cb0", "🌧  CUACA HUJAN  •  Pertumbuhan +3 / hari",
              "Perubahan Air:   Sayuran +20%   •   Buah +15%   •   Bunga +20%",
              "💡 Pertumbuhan tercepat & lahan terairi otomatis, hemat penyiraman."),
    "Kemarau": ("#ffd0a8", "#c05621", "🔥  CUACA KEMARAU  •  Pertumbuhan +1 / hari",
                "Perubahan Air:   Sayuran -30%   •   Buah -35%   •   Bunga -15%",
                "💡 Penguapan tinggi! Rutin siram tanaman terutama jenis buah."),
}


def ubah_terang(warna, faktor):
    """Mengubah kecerahan warna hex: lebih gelap (<1) atau lebih terang (>1)."""
    rgb = [min(255, int(int(warna[i:i + 2], 16) * faktor)) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(rgb)


# =============================================================================
# KOMPONEN TOMBOL KUSTOM 3D — [INHERITANCE] dari tk.Canvas & [ENCAPSULATION]
# =============================================================================
class TombolBulat(tk.Canvas):
    """Tombol kapsul 3D mengilap dengan lencana ikon bulat di sisi kiri."""

    def __init__(self, induk, teks, warna, aksi, lebar=184, tinggi=46, latar=KAYU):
        super().__init__(induk, width=lebar, height=tinggi, bg=latar,
                         highlightthickness=0, cursor="hand2")
        # [ENCAPSULATION] State internal tombol disimpan sebagai atribut private
        self.__teks, self.__warna, self.__aksi = teks, warna, aksi
        self.__lebar, self.__tinggi = lebar, tinggi
        self.__sorot, self.__turun = False, 0

        # Event binding untuk efek hover dan klik ditekan
        self.bind("<Enter>", lambda e: self.__atur(True, 0))
        self.bind("<Leave>", lambda e: self.__atur(False, 0))
        self.bind("<ButtonPress-1>", lambda e: self.__atur(True, 3))
        self.bind("<ButtonRelease-1>", self.__lepas)
        self.__gambar()

    def __kapsul(self, x1, y1, x2, y2, warna):
        """Menggambar bentuk kapsul (persegi panjang dengan ujung setengah lingkaran)."""
        d = max(4, y2 - y1)
        self.create_oval(x1, y1, x1 + d, y2, fill=warna, outline="")
        self.create_oval(x2 - d, y1, x2, y2, fill=warna, outline="")
        self.create_rectangle(x1 + d / 2, y1, x2 - d / 2, y2 + 1, fill=warna, outline="")

    def __gambar(self):
        """Merender ulang visual tombol kapsul 3D sesuai state hover/klik."""
        self.delete("all")
        w = ubah_terang(self.__warna, 1.16) if self.__sorot else self.__warna
        t = self.__turun
        lw, lh = self.__lebar, self.__tinggi
        ikon, label = self.__teks.split(" ", 1)

        # Bayangan 3D bawah & bingkai luar
        self.__kapsul(3, 7, lw - 3, lh - 2, ubah_terang(self.__warna, 0.48))
        self.__kapsul(3, 2 + t, lw - 3, lh - 7 + t, "#ffd32a" if self.__sorot else KREM)
        # Badan tombol & kilap cahaya di bagian atas
        self.__kapsul(5, 4 + t, lw - 5, lh - 9 + t, w)
        d_ikon = lh - 17
        self.__kapsul(8 + d_ikon, 6 + t, lw - 14, 13 + t, ubah_terang(w, 1.18))
        # Lencana lingkaran putih untuk ikon
        self.create_oval(8, 6 + t, 8 + d_ikon, 6 + t + d_ikon, fill="white", outline="")
        cy = 6 + t + d_ikon / 2
        self.create_text(8 + d_ikon / 2, cy, text=ikon, fill=self.__warna,
                         font=("Segoe UI Emoji", 10 if lh >= 44 else 9))
        self.create_text((10 + d_ikon + lw - 6) / 2, cy, text=label, fill="white",
                         font=("Segoe UI", 10 if lh >= 44 else 9, "bold"))

    def __atur(self, sorot, turun):
        """Mengubah status sorot/tekan tombol lalu menggambar ulang."""
        self.__sorot, self.__turun = sorot, turun
        self.__gambar()

    def __lepas(self, e):
        """Menjalankan fungsi aksi ketika klik mouse dilepas."""
        self.__atur(True, 0)
        self.__aksi()

    def ubah_teks(self, teks):
        """Mengubah label teks tombol secara dinamis."""
        self.__teks = teks
        self.__gambar()


class TombolMini(tk.Canvas):
    """Tombol kotak membulat 2 kolom khusus pengaturan audio (Efek & Musik)."""

    def __init__(self, induk, ikon, label, warna, aksi):
        super().__init__(induk, width=86, height=54, bg=KAYU_GELAP,
                         highlightthickness=0, cursor="hand2")
        # [ENCAPSULATION] Atribut private status aktif/nonaktif audio
        self.__ikon, self.__label, self.__warna, self.__aksi = ikon, label, warna, aksi
        self.__aktif = True
        self.__sorot, self.__turun = False, 0
        self.bind("<Enter>", lambda e: self.__atur(True, 0))
        self.bind("<Leave>", lambda e: self.__atur(False, 0))
        self.bind("<ButtonPress-1>", lambda e: self.__atur(True, 3))
        self.bind("<ButtonRelease-1>", self.__lepas)
        self.__gambar()

    def __kotak_bulat(self, x1, y1, x2, y2, warna, r=12):
        """Menggambar persegi panjang dengan sudut membulat."""
        titik = (x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
                 x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1)
        self.create_polygon(titik, smooth=True, fill=warna)

    def __gambar(self):
        """Merender tombol mini dengan warna aktif atau abu-abu saat OFF."""
        self.delete("all")
        base = self.__warna if self.__aktif else "#636e72"
        w = ubah_terang(base, 1.15) if self.__sorot else base
        t = self.__turun
        self.__kotak_bulat(3, 7, 83, 51, ubah_terang(base, 0.45))
        self.__kotak_bulat(3, 2 + t, 83, 46 + t, "#ffd32a" if self.__sorot else KREM)
        self.__kotak_bulat(5, 4 + t, 81, 44 + t, w)
        self.create_text(43, 18 + t, text=self.__ikon, fill="white",
                         font=("Segoe UI Emoji", 12))
        status = "ON" if self.__aktif else "OFF"
        self.create_text(43, 35 + t, text=f"{self.__label}: {status}", fill="white",
                         font=("Segoe UI", 8, "bold"))

    def __atur(self, sorot, turun):
        self.__sorot, self.__turun = sorot, turun
        self.__gambar()

    def __lepas(self, e):
        self.__atur(True, 0)
        self.__aksi()

    def set_status(self, aktif, ikon=None):
        """Memperbarui status ON/OFF dan ikon tombol mini."""
        self.__aktif = aktif
        if ikon:
            self.__ikon = ikon
        self.__gambar()


# =============================================================================
# CLASS UTAMA TEMA — [INHERITANCE] dari KebunGUI (gui.py)
# =============================================================================
class KebunGUICantik(KebunGUI):          # [INHERITANCE]
    """Mempercantik tampilan KebunGUI dengan tema kayu, panel benih, & papan cuaca."""

    def __init__(self, root):
        self.halaman = None
        self.kanvas_detail = None
        self.kanvas_benih_info = None
        self.filter_aktif = "Semua"
        self.pilihan_benih = list(PILIHAN)[0]
        super().__init__(root)             # memanggil constructor KebunGUI
        # [COMPOSITION] KebunGUICantik memiliki objek Musik untuk BGM
        self.musik = Musik()
        root.geometry("1220x720")
        root.minsize(1120, 660)
        root.configure(bg="#6ab04c")
        self.buat_panel_aksi()
        self.buat_panel_benih()
        self.buat_papan_cuaca()

    # =========================================================================
    # PAPAN KETERANGAN CUACA BAWAH & KARTU DETAIL PETAK
    # =========================================================================
    def buat_papan_cuaca(self):
        """Membuat banner informasi pengaruh cuaca aktif di bagian bawah layar."""
        luar = tk.Frame(self.root, bg=KAYU, padx=5, pady=5,
                        highlightthickness=3, highlightbackground=KAYU_GELAP)
        luar.pack(side="bottom", fill="x", padx=12, pady=8, before=self.kanvas)

        self.papan = tk.Frame(luar, pady=5, highlightthickness=2,
                              highlightbackground=KAYU_MUDA)
        self.papan.pack(fill="x")

        self.badge_cuaca = tk.Label(self.papan, font=("Segoe UI", 11, "bold"),
                                    fg=KREM, padx=16, pady=2)
        self.badge_cuaca.pack(pady=(1, 3))

        self.label_pengaruh = tk.Label(self.papan, font=("Segoe UI", 10, "bold"), fg=KAYU)
        self.label_pengaruh.pack()

        self.label_saran = tk.Label(self.papan, font=("Segoe UI", 9, "italic"), fg="#5c3a21")
        self.label_saran.pack(pady=(0, 1))
        self.perbarui_papan()

    def perbarui_papan(self):
        """Mengganti warna dan isi papan sesuai cuaca saat ini."""
        warna, pita, judul, pengaruh, saran = KETERANGAN[self.kebun.get_cuaca()]
        self.papan.config(bg=warna)
        self.badge_cuaca.config(text=judul, bg=pita)
        self.label_pengaruh.config(text=pengaruh, bg=warna)
        self.label_saran.config(text=saran, bg=warna)

    def perbarui_detail(self):
        """Menggambar ulang kartu detail tanaman terpilih di sidebar kiri."""
        c = self.kanvas_detail
        if not c:
            return
        c.delete("all")
        t = None if self.dipilih is None else self.petak[self.dipilih]

        # Header pita gelap kartu detail
        c.create_rectangle(0, 0, 224, 24, fill=KAYU_GELAP, outline="")
        if t is None:
            c.create_text(112, 12, text="🪴 PETAK TERPILIH", fill="#ffd32a",
                          font=("Segoe UI", 9, "bold"))
            c.create_text(112, 48, text="Belum ada tanaman dipilih", fill=KAYU,
                          font=("Segoe UI", 9, "bold"))
            c.create_text(112, 68, text="Klik tanaman di lahan untuk\nmelihat status & keunikan",
                          fill=KAYU_MUDA, font=("Segoe UI", 8), justify="center")
        else:
            # Menampilkan info polimorfik (get_info) dari objek tanaman terpilih
            jenis = type(t).__name__
            c.create_text(112, 12, text=f"🪴 {t.get_nama().upper()} ({jenis})",
                          fill="#ffd32a", font=("Segoe UI", 9, "bold"))
            c.create_text(112, 38,
                          text=f"Umur: {t.get_umur()}/{t.get_masa_panen()} hari   •   Air: {t.get_kadar_air()}%",
                          fill=KAYU, font=("Segoe UI", 8, "bold"))
            warna_st = "#27ae60" if t.siap_panen() else (
                "#c0392b" if t.get_kadar_air() < t.get_air_minimum() else "#2980b9")
            c.create_text(112, 56, text=f"Status: {t.get_status()}", fill=warna_st,
                          font=("Segoe UI", 8, "bold"))
            c.create_text(112, 76, text=f"★ {t.get_info()}", fill="#6b3e14",
                          font=("Segoe UI", 8, "italic"), width=208, justify="center")

    # =========================================================================
    # OVERRIDE METHOD AKSI DARI KebunGUI — [POLYMORPHISM]
    # =========================================================================
    def klik(self, e):
        """[POLYMORPHISM] Override: perbarui kartu detail setelah mengklik petak."""
        super().klik(e)
        self.perbarui_detail()

    def siram(self):
        """[POLYMORPHISM] Override: perbarui kartu detail kadar air setelah disiram."""
        super().siram()
        self.perbarui_detail()

    def panen(self):
        """[POLYMORPHISM] Override: perbarui kartu detail setelah dipanen."""
        super().panen()
        self.perbarui_detail()

    def lanjut(self):
        """[POLYMORPHISM] Override: perbarui papan cuaca & detail setelah ganti hari."""
        super().lanjut()
        self.perbarui_papan()
        self.perbarui_detail()

    # =========================================================================
    # PANEL KANAN: AKSI KEBUN, LAPORAN DATA, & PENGATURAN AUDIO
    # =========================================================================
    def buat_panel_aksi(self):
        """Menyusun ulang sidebar kanan menjadi 3 bagian terstruktur."""
        panel = self.pilih.master
        panel.configure(bg=KAYU, padx=10, highlightthickness=3,
                        highlightbackground=KAYU_GELAP)
        panel.pack_configure(side="right", fill="y", pady=0, before=self.kanvas)

        # Sembunyikan dropdown asli (jangan di-destroy agar klik() tetap bisa membacanya)
        for w in list(panel.winfo_children()):
            if w is self.pilih:
                w.pack_forget()
            else:
                w.destroy()

        # 1. Bagian Utama: Aksi Kebun
        header = tk.Frame(panel, bg=KAYU_GELAP, padx=10, pady=6,
                          highlightthickness=2, highlightbackground="#ffd32a")
        header.pack(side="top", fill="x", pady=(10, 8))
        tk.Label(header, text="⚒  AKSI KEBUN", bg=KAYU_GELAP, fg="#ffd32a",
                 font=("Segoe UI", 11, "bold")).pack()

        for teks, warna, aksi in [
                ("💧 Siram", "#2e86de", self.siram),
                ("🧺 Panen", "#e1a100", self.panen),
                ("⏩ Lanjut Hari", "#8854d0", self.lanjut)]:
            self.tombol(panel, teks, warna, aksi)

        # 2. Bagian Kedua: Laporan & Data
        tk.Frame(panel, bg=KAYU_MUDA, height=2).pack(side="top", fill="x", pady=(8, 6))
        tk.Label(panel, text="📊  LAPORAN & DATA", bg=KAYU, fg=KREM,
                 font=("Segoe UI", 9, "bold")).pack(side="top", pady=(0, 4))
        for teks, warna, aksi in [
                ("📈 Statistik", "#218c74", self.statistik),
                ("💾 Ekspor CSV", "#576574", self.ekspor)]:
            TombolBulat(panel, teks, warna, aksi, lebar=184, tinggi=40).pack(side="top", pady=2)

        # 3. Bagian Bawah: Pengaturan Audio (2 kolom) & Kembali ke Beranda
        box_audio = tk.Frame(panel, bg=KAYU_GELAP, padx=6, pady=7,
                             highlightthickness=2, highlightbackground=KAYU_MUDA)
        box_audio.pack(side="bottom", fill="x", pady=(6, 10))

        tk.Label(box_audio, text="⚙  PENGATURAN AUDIO", bg=KAYU_GELAP, fg="#ffd32a",
                 font=("Segoe UI", 8, "bold")).pack(pady=(0, 5))

        baris_audio = tk.Frame(box_audio, bg=KAYU_GELAP)
        baris_audio.pack()
        self.btn_efek_mini = TombolMini(baris_audio, "🔊", "Efek", "#d35400", self.atur_suara)
        self.btn_efek_mini.pack(side="left", padx=2)
        self.btn_musik_mini = TombolMini(baris_audio, "🎵", "Musik", "#8e44ad", self.atur_musik)
        self.btn_musik_mini.pack(side="left", padx=2)

        tk.Frame(box_audio, bg=KAYU_MUDA, height=1).pack(fill="x", pady=6)
        TombolBulat(box_audio, "↩ Menu Beranda", "#2d3436", self.ke_beranda,
                    lebar=174, tinggi=38, latar=KAYU_GELAP).pack()

    def tombol(self, induk, teks, warna, aksi):
        """[POLYMORPHISM] Override: memakai tombol kapsul 3D besar (TombolBulat)."""
        b = TombolBulat(induk, teks, warna, aksi)
        b.pack(side="top", pady=2)
        return b

    def atur_suara(self):
        """Menyalakan/mematikan efek suara dan memperbarui ikon tombol mini."""
        aktif = self.suara.ganti_aktif()
        self.btn_efek_mini.set_status(aktif, "🔊" if aktif else "🔇")

    def atur_musik(self):
        """Menyalakan/mematikan musik latar dan memperbarui ikon tombol mini."""
        aktif = self.musik.ganti_aktif()
        self.btn_musik_mini.set_status(aktif, "🎵" if aktif else "🔕")

    def ke_beranda(self):
        """Membersihkan layar kebun saat ini dan kembali ke halaman Beranda."""
        from beranda import Beranda
        self.hentikan_animasi()
        self.musik.tutup()
        if self.halaman and self.halaman.winfo_exists():
            self.halaman.destroy()
        for widget in self.root.winfo_children():
            widget.destroy()
        Beranda(self.root)

    # =========================================================================
    # PANEL KIRI: FILTER KATEGORI, KARTU BENIH, & STATUS PETAK TERPILIH
    # =========================================================================
    def buat_panel_benih(self):
        """Membangun sidebar kiri berisi tab filter kategori dan katalog kartu benih."""
        panel = tk.Frame(self.root, bg=KAYU, padx=10, highlightthickness=3,
                         highlightbackground=KAYU_GELAP)
        panel.pack(side="left", fill="y", before=self.kanvas)

        # Header papan nama panel kiri
        header = tk.Frame(panel, bg=KAYU_GELAP, padx=10, pady=6,
                          highlightthickness=2, highlightbackground="#ffd32a")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(10, 6))
        tk.Label(header, text="🌱  KATALOG BENIH", bg=KAYU_GELAP, fg="#ffd32a",
                 font=("Segoe UI", 11, "bold")).pack()

        # Tab filter kategori benih (Semua / Sayuran / Buah / Bunga)
        bar_tab = tk.Frame(panel, bg=KAYU)
        bar_tab.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 6))
        self.tab_tombol = {}
        for kat in ("Semua", "Sayuran", "Buah", "Bunga"):
            lbl = tk.Label(bar_tab, text=kat, bg=KAYU_MUDA, fg=KREM, cursor="hand2",
                           font=("Segoe UI", 8, "bold"), padx=7, pady=3)
            lbl.pack(side="left", padx=2, expand=True, fill="x")
            lbl.bind("<Button-1>", lambda e, k=kat: self.__set_filter(k))
            self.tab_tombol[kat] = lbl

        # Area grid kartu benih
        self.wadah_kartu = tk.Frame(panel, bg=KAYU)
        self.wadah_kartu.grid(row=2, column=0, columnspan=2)
        self.kartu = {}
        for pilihan in PILIHAN:
            c = tk.Canvas(self.wadah_kartu, width=106, height=92, bg=KREM, cursor="hand2",
                          highlightthickness=3, highlightbackground=KAYU_MUDA)
            c.bind("<Button-1>", lambda e, p=pilihan: self.pilih_benih(p))
            self.kartu[pilihan] = c

        # Kartu info benih terpilih (berbingkai kayu)
        self.kanvas_benih_info = tk.Canvas(panel, width=224, height=58, bg=KREM,
                                           highlightthickness=3, highlightbackground=KAYU_MUDA)
        self.kanvas_benih_info.grid(row=3, column=0, columnspan=2, pady=(8, 4))

        # Kartu status detail tanaman di lahan (berbingkai kayu & pita atas)
        self.kanvas_detail = tk.Canvas(panel, width=224, height=94, bg="#fff5cc",
                                       highlightthickness=3, highlightbackground="#d49b63")
        self.kanvas_detail.grid(row=4, column=0, columnspan=2, pady=4)

        self.pilih_benih(self.pilihan_benih)
        self.__set_filter("Semua")
        self.perbarui_detail()

    def __set_filter(self, kategori):
        """Menyaring tampilan kartu benih berdasarkan tab kategori."""
        self.filter_aktif = kategori
        for kat, lbl in self.tab_tombol.items():
            aktif = kat == kategori
            lbl.config(bg="#ffd32a" if aktif else KAYU_GELAP,
                       fg=KAYU if aktif else KREM)
        for c in self.kartu.values():
            c.grid_forget()
        tampil = [p for p in PILIHAN if kategori == "Semua" or f"({kategori})" in p]
        for n, pilihan in enumerate(tampil):
            self.kartu[pilihan].grid(row=n // 2, column=n % 2, padx=4, pady=3)
        if tampil and self.pilihan_benih not in tampil:
            self.pilih_benih(tampil[0])

    def __gambar_kartu_benih(self, c, pilihan, aktif):
        """Menggambar ulang kartu benih beserta badge jenis dan tanda centang."""
        c.delete("all")
        c.config(bg="#fff2b2" if aktif else KREM,
                 highlightbackground="#ffd32a" if aktif else KAYU_MUDA)
        nama, jenis_raw = pilihan.split()
        jenis = jenis_raw.strip("()")

        if aktif:
            c.create_oval(82, 5, 101, 24, fill="#27ae60", outline="white", width=1)
            c.create_text(91, 14, text="✓", fill="white", font=("Segoe UI", 9, "bold"))

        self.gambar_ikon(c, nama)
        c.create_text(53, 63, text=nama, fill=KAYU, font=("Segoe UI", 10, "bold"))

        warna_pill = WARNA_JENIS.get(jenis, KAYU_MUDA)
        c.create_rectangle(22, 74, 84, 88, fill=warna_pill, outline="")
        c.create_text(53, 81, text=jenis, fill="white", font=("Segoe UI", 7, "bold"))

    def pilih_benih(self, pilihan):
        """Memilih benih aktif dan menampilkan info masa panen & min air-nya."""
        self.pilihan_benih = pilihan
        if self.pilih.winfo_exists():
            self.pilih.set(pilihan)
        for p, c in self.kartu.items():
            self.__gambar_kartu_benih(c, p, p == pilihan)
        t = PILIHAN[pilihan]()           # instansiasi sementara untuk membaca atribut benih
        c = self.kanvas_benih_info
        if c:
            c.delete("all")
            c.create_rectangle(0, 0, 224, 20, fill=KAYU_MUDA, outline="")
            c.create_text(112, 10, text=f"📌 BENIH: {t.get_nama().upper()}",
                          fill=KREM, font=("Segoe UI", 8, "bold"))
            c.create_text(112, 39,
                          text=f"Masa panen: {t.get_masa_panen()} hari  •  Min air: {t.get_air_minimum()}%",
                          fill=KAYU, font=("Segoe UI", 8, "bold"))

    def gambar_ikon(self, c, nama):
        """Menggambar ilustrasi vektor benih di atas kartu."""
        def bulat(x, y, r, warna):
            c.create_oval(x - r, y - r, x + r, y + r, fill=warna, outline="")

        if nama == "Bayam":
            for x, y in [(42, 33), (64, 33), (53, 22)]:
                bulat(x, y, 13, "#27ae60")
            c.create_line(53, 29, 53, 50, fill="#145a32", width=3)
        elif nama == "Wortel":
            c.create_polygon(42, 24, 64, 24, 53, 52, fill="#ff8c1a")
            for x in (42, 53, 64):
                c.create_line(53, 24, x, 11, fill="#27ae60", width=4)
        elif nama == "Stroberi":
            c.create_polygon(36, 26, 53, 18, 70, 26, 53, 52, fill="#e84363", smooth=True)
            c.create_polygon(40, 20, 53, 11, 66, 20, 53, 25, fill="#27ae60")
        elif nama == "Tomat":
            bulat(53, 33, 17, "#e74c3c")
            c.create_polygon(42, 16, 53, 20, 64, 16, 53, 27, fill="#27ae60")
        else:                            # Mawar atau Matahari
            warna = "#e84118" if nama == "Mawar" else "#ffd32a"
            for n in range(8):
                a = n * math.pi / 4
                bulat(53 + math.cos(a) * 12, 31 + math.sin(a) * 12, 8, warna)
            bulat(53, 31, 9, "#8c1f0f" if nama == "Mawar" else "#6b3e14")

    def statistik(self):
        """[POLYMORPHISM] Override: membuka jendela HalamanStatistik (grafik panen)."""
        if self.halaman and self.halaman.winfo_exists():
            self.halaman.destroy()
        # [COMPOSITION] Membuat objek HalamanStatistik dengan data dari objek Kebun
        self.halaman = HalamanStatistik(self.root, self.kebun.get_statistik())

    # =========================================================================
    # GAMBAR LANGIT, PAPAN ATAS, & PENYESUAIAN LAYAR RESPONSIF
    # =========================================================================
    def gambar_langit(self):
        """[POLYMORPHISM] Override: menggambar awan berjalan & rintik hujan."""
        k, f = self.kanvas, self.frame
        cuaca = self.kebun.get_cuaca()
        for awal in (80, 400):                       # awan berjalan
            x = (awal + f) % 640
            for dx, dy, r in [(0, 0, 18), (22, -8, 24), (46, 0, 18)]:
                self.bulat(x + dx + 18, 32 + dy, r, "#f1f2f6")
        if cuaca == "Hujan":
            for n in range(35):                      # rintik hujan jatuh
                x, y = (n * 67) % 700 + 5, (n * 29 + f * 9) % 95
                k.create_line(x, y, x - 3, y + 10, fill="#e3f4ff", width=2)

    def __gambar_papan_atas(self, k, cx, batas):
        """Menggambar papan gantung kayu berisi info Hari, Cuaca, dan Total Panen."""
        cuaca = self.kebun.get_cuaca()
        lebar = 540
        x1, x2 = cx - lebar / 2, cx + lebar / 2
        y1 = max(12, (batas - 86) / 2 + 4)
        y2 = y1 + 82

        # Tali gantung papan dari atas layar
        for tx in (x1 + 52, x2 - 52):
            k.create_line(tx, 0, tx, y1 + 4, fill=KAYU, width=4)
            self.bulat(tx, y1 + 6, 5, "#ffd32a")

        # Bayangan & badan papan kayu ganda
        k.create_rectangle(x1 + 4, y1 + 5, x2 + 4, y2 + 5, fill=KAYU_GELAP, outline="")
        k.create_rectangle(x1, y1, x2, y2, fill=KAYU_MUDA, outline=KAYU, width=4)
        k.create_rectangle(x1 + 5, y1 + 5, x2 - 5, y2 - 5, fill="", outline="#d49b63", width=1)

        # Pita judul atas
        k.create_rectangle(cx - 125, y1 - 8, cx + 125, y1 + 16,
                           fill=KAYU, outline="#ffd32a", width=2)
        k.create_text(cx, y1 + 4, text="✿  KEBUN PINTAR  ✿", fill="#ffd32a",
                      font=("Segoe UI", 11, "bold"))

        # Tiga kartu informasi di tengah papan
        total_panen = sum(self.kebun.get_statistik().values())
        kartu = [
            ("📅 HARI KE", f"Hari {self.kebun.get_hari()}", "#fff8e1"),
            (f"{IKON_CUACA[cuaca]} CUACA", cuaca, KETERANGAN[cuaca][0]),
            ("🧺 TOTAL PANEN", f"{total_panen} Hasil", "#e8f8f5"),
        ]
        lebar_kartu, jarak = 160, 12
        mulai_x = cx - (3 * lebar_kartu + 2 * jarak) / 2
        for n, (judul, isi, warna_kartu) in enumerate(kartu):
            kx1 = mulai_x + n * (lebar_kartu + jarak)
            kx2 = kx1 + lebar_kartu
            ky1, ky2 = y1 + 24, y2 - 9
            k.create_rectangle(kx1, ky1, kx2, ky2, fill=warna_kartu, outline=KAYU, width=2)
            k.create_text((kx1 + kx2) / 2, ky1 + 13, text=judul, fill=KAYU_MUDA,
                          font=("Segoe UI", 8, "bold"))
            k.create_text((kx1 + kx2) / 2, ky1 + 33, text=isi, fill=KAYU,
                          font=("Segoe UI", 12, "bold"))

    def sesuaikan(self):
        """[POLYMORPHISM] Override: menyesuaikan langit, pagar, bunga, & papan atas."""
        super().sesuaikan()
        k = self.kanvas
        w, h = k.winfo_width(), k.winfo_height()
        if w < 100 or h < 100:
            return
        s, kiri = self.skala, self.geser_x
        bawah = self.geser_y + 485 * s
        batas = self.geser_y + 105 * s
        cuaca = self.kebun.get_cuaca()

        # Langit penuh selebar layar
        langit = k.create_rectangle(0, 0, w, batas, outline="", fill=LANGIT[cuaca])
        k.tag_lower(langit)

        # Matahari di pojok kanan atas layar aktual agar tidak tertabrak papan tengah
        if cuaca != "Hujan":
            r = (26 if cuaca == "Cerah" else 34) + math.sin(self.frame * 0.15) * 3
            mx, my = w - 68, batas * 0.48
            for n in range(8):
                a = self.frame * 0.03 + n * math.pi / 4
                k.create_line(mx + math.cos(a) * (r + 5), my + math.sin(a) * (r + 5),
                              mx + math.cos(a) * (r + 14), my + math.sin(a) * (r + 14),
                              fill="#ffdd33", width=3)
            self.bulat(mx, my, r, "#ffdd33")

        # Pagar kayu pembatas langit dan lahan
        k.create_rectangle(0, batas - 2 * s, w, batas + 3 * s, fill=KAYU_MUDA, outline="")
        x = 4
        while x < w:
            k.create_polygon(x, batas + 7 * s, x, batas - 5 * s, x + 5 * s, batas - 10 * s,
                             x + 10 * s, batas - 5 * s, x + 10 * s, batas + 7 * s,
                             fill=KAYU_MUDA, outline=KAYU)
            x += 28 * s

        # Bunga-bunga kecil penghias area rumput di luar lahan
        for n in range(60):
            x = (n * 137) % w
            y = batas + 25 + (n * 89) % max(h - batas - 35, 1)
            if x < kiri or x > kiri + 710 * s or y > bawah:
                warna = ("#ffffff", "#ffd32a", "#ff9ff3")[n % 3]
                for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4)]:
                    self.bulat(x + dx, y + dy, 4, warna)
                self.bulat(x, y, 3, "#e67e22")

        # Papan informasi atas digambar terakhir tepat di tengah layar
        self.__gambar_papan_atas(k, w / 2, batas)