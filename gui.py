"""
=============================================================================
FILE: gui.py
PERAN: Antarmuka utama permainan berbasis Tkinter Canvas (grid 12 petak,
       animasi tanaman, partikel air/panen, dan kontrol aksi). Menjadi
       Parent Class bagi KebunGUICantik (tema.py).
PILAR PBO UTAMA:
  1. [COMPOSITION]   : KebunGUI memiliki objek Kebun (self.kebun) dan objek
                       Suara (self.suara), serta menampung objek-objek
                       Tanaman di dalam list self.petak.
  2. [POLYMORPHISM]  : Pada gambar_hasil(), bentuk visual tanaman matang
                       menyesuaikan tipe objeknya (Bunga, Buah, Sayuran).
=============================================================================
"""
import math
import random
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from kebun import Kebun
from sayuran import Sayuran
from buah import Buah
from bunga import Bunga
from suara import Suara

# Pilihan benih -> fungsi factory pembuat objek subkelas Tanaman
PILIHAN = {
    "Bayam (Sayuran)": lambda: Sayuran("Bayam", 6),
    "Wortel (Sayuran)": lambda: Sayuran("Wortel", 8),
    "Stroberi (Buah)": lambda: Buah("Stroberi"),
    "Tomat (Buah)": lambda: Buah("Tomat"),
    "Mawar (Bunga)": lambda: Bunga("Mawar", "Merah"),
    "Matahari (Bunga)": lambda: Bunga("Matahari", "Kuning"),
}
LANGIT = {"Cerah": "#8fd3ff", "Hujan": "#8899aa", "Kemarau": "#ffb561"}
W, H = 165, 115   # lebar & tinggi dasar satu petak lahan


def posisi(i):
    """Menghitung koordinat sudut kiri atas petak ke-i (grid 4 kolom x 3 baris)."""
    return 15 + (i % 4) * (W + 7), 115 + (i // 4) * (H + 7)


class KebunGUI:
    """Class dasar GUI permainan kebun; diwarisi oleh KebunGUICantik."""

    def __init__(self, root):
        self.root = root
        # [COMPOSITION] KebunGUI memiliki objek Kebun dan Suara
        self.kebun = Kebun()
        self.suara = Suara()
        self.petak = [None] * Kebun.KAPASITAS   # slot posisi objek Tanaman di lahan
        self.lahir = [0] * Kebun.KAPASITAS      # frame saat benih ditanam (untuk animasi)
        self.dipilih = None
        self.frame = 0                          # penghitung frame animasi
        self.partikel = []                      # daftar partikel tetes air & teks melayang
        self.jadwal_animasi = None
        self.skala, self.geser_x, self.geser_y = 1, 0, 0   # parameter skala responsif
        root.title("Kebun Pintar - Kelompok 8")
        root.configure(bg="#6ab04c")
        root.minsize(720, 540)                  # batas minimal jendela agar tombol tidak terpotong

        # Bar tombol bawah & kanvas utama lahan kebun
        bar = tk.Frame(root, bg="#6ab04c")
        bar.pack(side="bottom", pady=8)
        self.kanvas = tk.Canvas(root, width=710, height=485,
                                bg="#6ab04c", highlightthickness=0)
        self.kanvas.pack(fill="both", expand=True)
        self.kanvas.bind("<Button-1>", self.klik)

        self.pilih = ttk.Combobox(bar, values=list(PILIHAN), state="readonly", width=18)
        self.pilih.current(0)
        self.pilih.pack(side="left", padx=4)
        for teks, warna, aksi in [
                ("💧 Siram", "#2e86de", self.siram), ("🧺 Panen", "#e1a100", self.panen),
                ("⏩ Lanjut Hari", "#8854d0", self.lanjut), ("📊 Statistik", "#218c74", self.statistik),
                ("💾 Ekspor", "#576574", self.ekspor)]:
            self.tombol(bar, teks, warna, aksi)
        self.btn_suara = self.tombol(bar, "🔊 ON", "#b33939", self.atur_suara)
        self.animasi()

    def tombol(self, induk, teks, warna, aksi):
        """Membuat tombol standar Tkinter (akan di-override di KebunGUICantik & KebunGUIAkhir)."""
        b = tk.Button(induk, text=teks, bg=warna, fg="white", bd=3, cursor="hand2",
                      font=("Segoe UI", 10, "bold"), command=aksi)
        b.pack(side="left", padx=2)
        b.bind("<Enter>", lambda e: b.config(bg="#2d3436"))
        b.bind("<Leave>", lambda e: b.config(bg=warna))
        return b

    # =========================================================================
    # LOOP ANIMASI & RENDER KANVAS
    # =========================================================================
    def animasi(self):
        """Memperbarui frame animasi & partikel sekitar 20 FPS (setiap 50 ms)."""
        self.frame += 1
        for p in self.partikel:
            p["y"] += p["vy"]
            p["umur"] -= 1
        self.partikel = [p for p in self.partikel if p["umur"] > 0]
        self.gambar()
        self.jadwal_animasi = self.root.after(50, self.animasi)

    def hentikan_animasi(self):
        """Menghentikan loop animasi kanvas sebelum berpindah ke halaman Beranda."""
        if self.jadwal_animasi:
            self.root.after_cancel(self.jadwal_animasi)
            self.jadwal_animasi = None

    def bulat(self, x, y, r, warna):
        """Helper menggambar lingkaran pada kanvas."""
        self.kanvas.create_oval(x - r, y - r, x + r, y + r, fill=warna, outline="")

    def gambar_langit(self):
        """Menggambar langit, matahari, awan berjalan, hujan, & papan info dasar."""
        k, f = self.kanvas, self.frame
        cuaca = self.kebun.get_cuaca()
        k.create_rectangle(0, 0, 710, 105, fill=LANGIT[cuaca], outline="")
        if cuaca != "Hujan":                         # matahari berdenyut
            r = (30 if cuaca == "Cerah" else 40) + math.sin(f * 0.15) * 3
            for n in range(8):                       # sinar berputar
                a = f * 0.03 + n * math.pi / 4
                k.create_line(635 + math.cos(a) * (r + 5), 52 + math.sin(a) * (r + 5),
                              635 + math.cos(a) * (r + 15), 52 + math.sin(a) * (r + 15),
                              fill="#ffdd33", width=3)
            self.bulat(635, 52, r, "#ffdd33")
        for awal in (80, 400):                       # awan berjalan
            x = (awal + f) % 640
            for dx, dy, r in [(0, 0, 18), (22, -8, 24), (46, 0, 18)]:
                self.bulat(x + dx + 18, 32 + dy, r, "#f1f2f6")
        if cuaca == "Hujan":
            for n in range(35):                      # rintik hujan jatuh
                x, y = (n * 67) % 700 + 5, (n * 29 + f * 9) % 95
                k.create_line(x, y, x - 3, y + 10, fill="#e3f4ff", width=2)
        # papan judul digambar terakhir agar tidak tertimpa hujan
        k.create_rectangle(12, 12, 440, 94, fill="#fff8e1", outline="#8d5a34", width=3)
        k.create_text(28, 40, anchor="w", font=("Segoe UI", 19, "bold"), fill="#4a2c14",
                      text=f"Hari ke-{self.kebun.get_hari()}  •  {cuaca}")
        k.create_text(28, 74, anchor="w", font=("Segoe UI", 10), fill="#4a2c14",
                      text="Klik petak kosong untuk menanam, klik tanaman untuk memilih.")

    def gambar(self):
        """Merender ulang seluruh elemen kanvas (langit, 12 petak, tanaman, partikel)."""
        k = self.kanvas
        k.delete("all")
        self.gambar_langit()
        for i, t in enumerate(self.petak):
            x, y = posisi(i)
            k.create_rectangle(x, y, x + W, y + H, fill="#8d5a34", width=4,
                               outline="#fff200" if i == self.dipilih else "#5c3a21")
            for n in range(1, 4):                    # garis alur tanah
                k.create_line(x + 8, y + n * 28, x + W - 8, y + n * 28, fill="#7a4b29")
            if t:
                self.gambar_tanaman(i, t, x, y)
            else:
                k.create_text(x + W / 2, y + H / 2, text="+", fill="#d9b38c",
                              font=("Segoe UI", 26))
        for p in self.partikel:
            if p["teks"]:
                # bayangan hitam tipis agar teks melayang terbaca jelas
                k.create_text(p["x"] + 1, p["y"] + 1, text=p["teks"], fill="#2d1b0e",
                              font=("Segoe UI", 12, "bold"))
                k.create_text(p["x"], p["y"], text=p["teks"],
                              fill=p.get("warna", "#fff200"),
                              font=("Segoe UI", 12, "bold"))
            else:
                self.bulat(p["x"], p["y"], 4, "#5cc8ff")
        self.sesuaikan()

    def sesuaikan(self):
        """Menyesuaikan skala dan posisi gambar kanvas mengikuti ukuran jendela."""
        k = self.kanvas
        w, h = k.winfo_width(), k.winfo_height()
        if w < 100 or h < 100:                       # jendela belum tampil penuh
            return
        s = min(w / 710, h / 485)                    # skala proporsional agar tidak gepeng
        self.skala = s
        self.geser_x, self.geser_y = (w - 710 * s) / 2, (h - 485 * s) / 2
        k.scale("all", 0, 0, s, s)
        k.move("all", self.geser_x, self.geser_y)
        for item in k.find_all():                    # ukuran font ikut diskalakan
            if k.type(item) == "text":
                nama, ukuran, *gaya = k.tk.splitlist(k.itemcget(item, "font"))
                k.itemconfig(item, font=(nama, max(7, int(int(ukuran) * s)), *gaya))

    # =========================================================================
    # VISUALISASI PERTUMBUHAN TANAMAN & BENTUK HASIL PANEN
    # =========================================================================
    def gambar_tanaman(self, i, t, x, y):
        """Menggambar fase tumbuh tanaman, status umur, dan bar kadar air di petak."""
        k, f = self.kanvas, self.frame
        cx, dasar = x + W / 2, y + 72
        progres = min(t.get_umur() / t.get_masa_panen(), 1)
        layu = t.get_kadar_air() < t.get_air_minimum()
        muncul = min((f - self.lahir[i]) / 12, 1)    # animasi muncul saat baru ditanam
        goyang = math.sin(f * 0.12 + i) * (1 if layu else 4)
        daun = "#c9b037" if layu else "#2ecc40"
        if progres == 0:                             # fase benih berdenyut
            r = (7 + math.sin(f * 0.2 + i)) * muncul
            k.create_oval(cx - r, dasar - r, cx + r, dasar + 2, fill="#f5deb3")
        else:
            tinggi = (18 + 30 * progres) * muncul
            px, atas = cx + goyang, dasar - tinggi
            k.create_line(cx, dasar, cx + goyang / 3, dasar - tinggi / 2, px, atas,
                          smooth=True, fill=daun, width=5)
            turun = 6 if layu else 0
            for arah in (-1, 1):                     # daun melambai kiri-kanan
                ujung = dasar - 22 + turun + math.sin(f * 0.15 + i) * 3 * arah
                k.create_polygon(cx, dasar - 14, cx + 14 * arah, ujung - 8,
                                 cx + 28 * arah, ujung, cx + 14 * arah, ujung + 7,
                                 smooth=True, fill=daun)
            if t.siap_panen():
                self.gambar_hasil(t, px, atas + 8, i)
                for n in range(3):                   # kilauan bintang saat siap panen
                    if (f + n * 7 + i * 3) % 24 < 12:
                        k.create_text(cx - 50 + n * 50, y + 18 + (n % 2) * 30,
                                      text="✦", fill="#fff6a0", font=("Segoe UI", 12))
        k.create_text(cx, y + 85, fill="white", font=("Segoe UI", 9, "bold"),
                      text=f"{t.get_nama()}  {min(t.get_umur(), t.get_masa_panen())}/"
                           f"{t.get_masa_panen()}  {t.get_status()}")
        air = t.get_kadar_air()                      # indikator bar kadar air
        k.create_rectangle(x + 15, y + 98, x + W - 15, y + 107, fill="#ddd", outline="")
        k.create_rectangle(x + 15, y + 98, x + 15 + (W - 30) * air / 100, y + 107,
                           fill="#ff4d4d" if layu else "#3fa9ff", outline="")

    def gambar_hasil(self, t, cx, cy, i):
        """[POLYMORPHISM] Bentuk & animasi tanaman matang berbeda untuk Bunga, Buah, Sayuran."""
        nama, f = t.get_nama(), self.frame
        if isinstance(t, Bunga):                     # kelopak bunga berputar
            warna = "#e84118" if nama == "Mawar" else "#ffd32a"
            for n in range(8):
                a = f * 0.05 + n * math.pi / 4
                self.bulat(cx + math.cos(a) * 12, cy + math.sin(a) * 12, 8, warna)
            self.bulat(cx, cy, 8, "#8c1f0f" if nama == "Mawar" else "#6b3e14")
        elif isinstance(t, Buah):                    # buah bergantung naik turun
            for n, (dx, dy) in enumerate([(-16, 10), (15, 6), (0, -8)]):
                by = cy + dy + math.sin(f * 0.2 + n * 2 + i) * 2
                self.bulat(cx + dx, by, 10, "#ff3b3b")
                self.bulat(cx + dx - 3, by - 3, 3, "#ffb3b3")   # kilap cahaya
        elif nama == "Wortel":
            self.kanvas.create_polygon(cx - 12, cy + 10, cx + 12, cy + 10, cx, cy + 42,
                                       fill="#ff8c1a")
            for dx in (-12, 0, 12):
                self.kanvas.create_line(cx, cy + 10, cx + dx, cy - 14, fill="#1e9e3a", width=5)
        else:                                        # bayam mengembang
            r = 13 + math.sin(f * 0.15 + i)
            for dx, dy in [(-14, 6), (14, 6), (0, -6), (0, 8)]:
                self.bulat(cx + dx, cy + dy, r, "#1e9e3a")

    # =========================================================================
    # AKSI INTERAKSI PEMAIN (KLIK PETAK, SIRAM, PANEN, LANJUT HARI, EKSPOR)
    # =========================================================================
    def klik(self, e):
        """Menangani klik mouse pada petak: menanam benih jika kosong atau memilih petak."""
        ex = (e.x - self.geser_x) / self.skala
        ey = (e.y - self.geser_y) / self.skala
        for i in range(Kebun.KAPASITAS):
            x, y = posisi(i)
            if x <= ex <= x + W and y <= ey <= y + H:
                if self.petak[i] is None:
                    t = PILIHAN[self.pilih.get()]()
                    if self.kebun.tanam(t):
                        self.petak[i], self.lahir[i] = t, self.frame
                        self.suara.putar("tanam")
                self.dipilih = i

    def terpilih(self):
        """Mengembalikan objek tanaman pada petak terpilih atau memberi peringatan jika kosong."""
        t = None if self.dipilih is None else self.petak[self.dipilih]
        if t is None:
            self.suara.putar("salah")
            self.partikel.append({"x": 355, "y": 140, "vy": -1.5,
                                  "umur": 28, "teks": "Pilih tanaman dulu!",
                                  "warna": "#ff7675"})
        return t

    def siram(self):
        """Menyiram tanaman terpilih & memunculkan efek partikel tetesan air."""
        t = self.terpilih()
        if t:
            t.siram()
            self.suara.putar("siram")
            x, y = posisi(self.dipilih)
            for _ in range(18):                      # partikel tetesan air
                self.partikel.append({"x": x + random.randint(25, W - 25),
                                      "y": y + random.randint(0, 25),
                                      "vy": 4, "umur": random.randint(8, 15), "teks": ""})

    def panen(self):
        """Memanen tanaman terpilih jika sudah siap panen."""
        t = self.terpilih()
        if not t:
            return
        x, y = posisi(self.dipilih)
        if self.kebun.panen(t):
            self.petak[self.dipilih] = None
            self.partikel.append({"x": x + W / 2, "y": y + 60, "vy": -2,
                                  "umur": 25, "teks": f"+1 {t.get_nama()}!",
                                  "warna": "#fff200"})
            self.suara.putar("panen")
        else:
            self.suara.putar("salah")
            self.partikel.append({
                "x": x + W / 2, "y": y + 45, "vy": -1.5, "umur": 28,
                "teks": f"Belum matang! ({t.get_umur()}/{t.get_masa_panen()})",
                "warna": "#ff7675"
            })

    def lanjut(self):
        """Memajukan simulasi 1 hari ke depan."""
        self.kebun.lanjut_hari()
        self.suara.putar("hari")

    def atur_suara(self):
        """Menyalakan atau mematikan efek suara."""
        aktif = self.suara.ganti_aktif()
        self.btn_suara.config(text="🔊 ON" if aktif else "🔇 OFF")

    def statistik(self):
        """Menampilkan ringkasan statistik panen (di-override oleh KebunGUICantik)."""
        data = self.kebun.get_statistik()
        teks = "\n".join(f"{n}: {j}" for n, j in data.items())
        messagebox.showinfo("Statistik Panen", teks or "Belum ada panen.")

    def ekspor(self):
        """Membuka dialog simpan file dan mengekspor riwayat panen ke format CSV."""
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV", "*.csv")],
            initialfile="riwayat_panen.csv")
        if not path:
            return
        try:
            self.kebun.ekspor_csv(path)
            self.suara.putar("panen")
            self.partikel.append({"x": 355, "y": 140, "vy": -1.5,
                                  "umur": 32, "teks": "Laporan CSV tersimpan!",
                                  "warna": "#55efc4"})
        except OSError as e:   # misalnya file sedang dibuka di Microsoft Excel
            self.suara.putar("salah")
            messagebox.showerror("Gagal", str(e))