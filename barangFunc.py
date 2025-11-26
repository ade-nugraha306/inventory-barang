import tkinter as tk
from tkinter import messagebox
from configDB import simpandata

class BarangFunc:
    def __init__(self, app):
        self.app = app   # referensi ke class utama

    def input_barang(self):
        self.app.clear_frame()

        frame = tk.Frame(self.app.main_frame, bg="#c8ff00", bd=2, relief="ridge")
        frame.pack(padx=30, pady=10, ipadx=20)

        self.app.var_kode = tk.StringVar()
        self.app.var_nama = tk.StringVar()
        self.app.var_satuan = tk.StringVar()

        tk.Label(frame, text="Kode Barang").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        tk.Entry(frame, width=10, textvariable=self.app.var_kode).grid(row=0, column=1)

        tk.Label(frame, text="Nama Barang").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        tk.Entry(frame, width=30, textvariable=self.app.var_nama).grid(row=1, column=1)

        tk.Label(frame, text="Satuan Barang").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        tk.Entry(frame, width=5, textvariable=self.app.var_satuan).grid(row=2, column=1)

        tk.Button(frame, text="Simpan Data", bg="lightblue",
                  command=self.on_simpan).grid(row=3, column=1, pady=5, sticky="w")

        tk.Button(frame, text="Keluar", bg="lightblue",
                  command=self.app.clear_frame).grid(row=4, column=1, sticky="w")

    def on_simpan(self):
        kode = self.app.var_kode.get().strip()
        nama = self.app.var_nama.get().strip()
        satuan = self.app.var_satuan.get().strip()

        sukses = simpandata((kode, nama, satuan))
        if sukses:
            messagebox.showinfo("Simpan Barang", "Data Berhasil Disimpan")