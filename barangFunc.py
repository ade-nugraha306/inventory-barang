import tkinter as tk
from tkinter import messagebox
from configDB import simpandata

class BarangFunc:
    def __init__(self, app):
        self.app = app   # referensi ke class utama

    def input_barang(self):
        self.app.clear_frame()
        tk.Label(
            self.app.main_frame,
            text="Form Input Barang",
            font=("Times New Roman", 14, "bold"),
            bg="#c8ff00",
        )

        frame_inBrg = tk.Frame(self.app.main_frame, bg="#c8ff00", bd=2, relief="ridge")
        frame_inBrg.pack(padx=30, pady=10, ipadx=20)

        self.var_kode = tk.StringVar()
        self.var_nama = tk.StringVar()
        self.var_satuan = tk.StringVar()

        tk.Label(frame_inBrg, text="Kode Barang").grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )
        tk.Entry(frame_inBrg, width=10, textvariable=self.var_kode).grid(
            row=0, column=1, padx=5, pady=5, sticky="w"
        )

        tk.Label(frame_inBrg, text="Nama Barang").grid(
            row=1, column=0, padx=5, pady=5, sticky="w"
        )
        tk.Entry(frame_inBrg, width=30, textvariable=self.var_nama).grid(
            row=1, column=1, padx=5, pady=5, sticky="w"
        )

        tk.Label(frame_inBrg, text="Satuan Barang").grid(
            row=2, column=0, padx=5, pady=5, sticky="w"
        )
        tk.Entry(frame_inBrg, width=5, textvariable=self.var_satuan).grid(
            row=2, column=1, padx=5, pady=5, sticky="w"
        )

        tk.Button(
            frame_inBrg,
            text="Simpan Data",
            bg="lightblue",
            width=10,
            command=self.on_simpan,
        ).grid(row=3, column=1, padx=5, pady=5, sticky="w")
        tk.Button(
            frame_inBrg,
            text="Keluar",
            bg="lightblue",
            width=10,
            command=self.app.clear_frame,
        ).grid(row=4, column=1, padx=5, pady=5, sticky="w")

    def on_simpan(self):
        kode = self.var_kode.get().strip()
        nama = self.var_nama.get().strip()
        satuan = self.var_satuan.get().strip()

        sukses = simpandata((kode, nama, satuan))
        if sukses:
            messagebox.showinfo("Simpan Barang", "Data Berhasil di Simpan")
