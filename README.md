<div align="center">

  <img src="logo_unesa.png" alt="Logo UNESA" width="105"/>

  <h1>🌱 Kebun Pintar</h1>

  <p>
    <strong>Tugas Akhir (UAS) Mata Kuliah Pemrograman Berorientasi Objek (PBO)</strong><br>
    Program Studi D4 Manajemen Informatika - Fakultas Vokasi<br>
    <strong>Universitas Negeri Surabaya (UNESA)</strong>
  </p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=FFD43B&labelColor=1E293B" alt="Python"/>
    <img src="https://img.shields.io/badge/GUI-Tkinter-10B981?style=for-the-badge&logo=windowsterminal&logoColor=white&labelColor=1E293B" alt="Tkinter"/>
    <img src="https://img.shields.io/badge/Paradigm-OOP-F59E0B?style=for-the-badge&logo=codepen&logoColor=white&labelColor=1E293B" alt="OOP"/>
    <img src="https://img.shields.io/badge/Status-Active-22C55E?style=for-the-badge&logo=github&logoColor=white&labelColor=1E293B" alt="Status"/>
  </p>

</div>

---

## 📖 Deskripsi Proyek

<p align="justify">
  <strong>Kebun Pintar</strong> adalah aplikasi desktop simulasi edukatif berbasis Python GUI (<code>Tkinter</code>) yang menerapkan konsep <strong>Pemrograman Berorientasi Objek (Object-Oriented Programming / OOP)</strong> secara menyeluruh. Aplikasi ini mensimulasikan pengelolaan ekosistem kebun virtual interaktif - mulai dari penanaman berbagai varietas tanaman, perawatan rutin (penyiraman &amp; pemupukan), pengaruh cuaca dinamis, pemantauan statistik pertumbuhan, hingga umpan balik efek suara dan musik latar.
</p>

---

## 🎯 Tujuan & Fitur Utama

<p align="justify">
  Proyek ini dikembangkan untuk memenuhi proyek akhir mata kuliah Pemrograman Berorientasi Objek sekaligus menghadirkan media pembelajaran interaktif mengenai manajemen ekosistem pertanian virtual. Beberapa fitur utama di dalamnya meliputi:
</p>

* **🌱 Manajemen Varietas Tanaman:** Menanam dan merawat tiga kategori utama tanaman (**Buah**, **Bunga**, dan **Sayuran**) yang masing-masing memiliki karakteristik pertumbuhan berbeda.
* **🌦️ Sistem Cuaca Dinamis:** Simulasi perubahan kondisi cuaca (cerah, mendung, hujan) yang memengaruhi tingkat kelembapan air dan kesehatan tanaman secara otomatis.
* **📊 Statistik & Pemantauan Kebun:** Menampilkan ringkasan kondisi seluruh tanaman, status pertumbuhan, dan performa perawatan kebun secara *real-time*.
* **🎵 Pengalaman Audio & Tema Visual:** Dilengkapi musik latar (BGM), efek suara (SFX) pada setiap interaksi pengguna, serta pengaturan tema tampilan yang nyaman.

---

## 🎮 Cara Bermain

<p align="justify">
  Pemain berperan sebagai pengelola kebun virtual yang bertugas menjaga seluruh tanaman tetap sehat hingga mencapai fase tumbuh maksimal:
</p>

1. **Mulai dari Halaman Beranda:** Jalankan aplikasi, atur preferensi musik/suara atau tema tampilan jika diperlukan, lalu masuk ke area kebun utama.
2. **Pilih & Tanam Bibit:** Tambahkan bibit tanaman pilihan (**Buah**, **Bunga**, atau **Sayuran**) ke dalam slot lahan yang tersedia.
3. **Lakukan Perawatan Rutin:** Pantau indikator air, nutrisi, dan kesehatan masing-masing tanaman - lakukan **penyiraman** saat kelembapan menurun dan berikan **pupuk** untuk mempercepat pertumbuhan.
4. **Antisipasi Perubahan Cuaca:** Perhatikan kondisi cuaca yang sedang berlangsung (misalnya saat hujan tiba, kebutuhan penyiraman akan berkurang otomatis).
5. **Pantau Statistik:** Buka menu statistik untuk mengevaluasi perkembangan seluruh tanaman di kebunmu.

---

## 👥 Tim Pengembang (Kelompok 8)

<div align="center">
  <table>
    <thead>
      <tr>
        <th align="center">No</th>
        <th align="center">NIM</th>
        <th align="left">Nama Lengkap</th>
        <th align="left">Peran &amp; Tanggung Jawab Modul</th>
        <th align="center">Branch</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td align="center"><strong>1</strong></td>
        <td align="center"><code>25091397xxx</code></td>
        <td align="left"><strong>Ilham Budiono</strong></td>
        <td align="left"><strong>Project Lead &amp; UI/UX Architect</strong> - Antarmuka utama (<code>gui.py</code>), beranda (<code>beranda.py</code>), tema (<code>tema.py</code>), &amp; entry point (<code>main.py</code>)</td>
        <td align="center"><code>fitur-gui</code></td>
      </tr>
      <tr>
        <td align="center"><strong>2</strong></td>
        <td align="center"><code>25091397322</code></td>
        <td align="left"><strong>Rizky Caesar Ramadhana</strong></td>
        <td align="left"><strong>Environment &amp; Audio Engineer</strong> - Cuaca dinamis (<code>cuaca.py</code>), statistik (<code>statistik.py</code>), efek suara (<code>suara.py</code>), &amp; musik (<code>musik.py</code>)</td>
        <td align="center"><code>fitur-cuaca-audio</code></td>
      </tr>
      <tr>
        <td align="center"><strong>3</strong></td>
        <td align="center"><code>25091397xxx</code></td>
        <td align="left"><strong>Muhammad Amir Pasya</strong></td>
        <td align="left"><strong>Core Domain &amp; OOP Architect</strong> - Logika kebun (<code>kebun.py</code>), superclass (<code>tanaman.py</code>), &amp; subclass (<code>buah.py</code>, <code>bunga.py</code>, <code>sayuran.py</code>)</td>
        <td align="center"><code>fitur - tanaman</code></td>
      </tr>
    </tbody>
  </table>
</div>

---

## 🏛️ Implementasi Pilar Pemrograman Berorientasi Objek (OOP)

<p align="justify">
  Arsitektur kode <strong>Kebun Pintar</strong> dibangun di atas empat pilar utama Pemrograman Berorientasi Objek agar mudah dikembangkan dan dipelihara secara modular:
</p>

1. **Encapsulation (Enkapsulasi):** Atribut internal tanaman (tingkat air, nutrisi, fase pertumbuhan, dan kesehatan) dilindungi serta diakses melalui metode terkontrol.
2. **Inheritance (Pewarisan):** Class <code>Tanaman</code> berperan sebagai *superclass* yang mewariskan atribut dan perilaku dasar kepada class turunan (<code>Buah</code>, <code>Bunga</code>, dan <code>Sayuran</code>).
3. **Polymorphism (Polimorfisme):** Setiap jenis tanaman memiliki perilaku khusus (*method overriding*) dalam merespons penyiraman, pemupukan, maupun perubahan cuaca.
4. **Abstraction (Abstraksi):** Pemisahan tanggung jawab (*separation of concerns*) yang tegas antara logika domain inti, sistem lingkungan/audio, dan antarmuka pengguna (GUI).

---

## 📂 Struktur Direktori Proyek

```text
kebun-Pintar-OOP/
├── main.py             # Entry point utama untuk menjalankan aplikasi
├── gui.py              # Pengelola tampilan utama dan navigasi antarmuka
├── beranda.py          # Halaman beranda dan informasi awal aplikasi
├── tema.py             # Konfigurasi palet warna, font, dan gaya tampilan
├── kebun.py            # Logika manajemen lahan dan daftar tanaman
├── tanaman.py          # Superclass (induk) untuk seluruh objek tanaman
├── buah.py             # Subclass tanaman kategori buah
├── bunga.py            # Subclass tanaman kategori bunga
├── sayuran.py          # Subclass tanaman kategori sayuran
├── cuaca.py            # Simulasi perubahan cuaca dan dampaknya ke tanaman
├── statistik.py        # Perhitungan dan visualisasi data statistik kebun
├── musik.py            # Pengelola musik latar (BGM) aplikasi
├── suara.py            # Pengelola efek suara (SFX) interaksi pengguna
├── logo_unesa.png      # Aset logo resmi Universitas Negeri Surabaya
├── .gitignore          # Konfigurasi pengecualian file cache/lokal Git
└── README.md           # Dokumentasi resmi proyek
