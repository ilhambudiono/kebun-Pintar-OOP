"""Titik awal program. Jalankan: python main.py"""
import tkinter as tk
from beranda import Beranda

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Kebun Pintar - Kelompok 8")
    root.geometry("1180x650")
    try:
        root.state("zoomed")     # langsung layar penuh di Windows
    except tk.TclError:
        pass
    Beranda(root)
    root.mainloop()