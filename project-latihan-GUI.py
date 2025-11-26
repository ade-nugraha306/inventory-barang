import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from mysql.connector import errors

# Config Database
db_config = {"host": "localhost", "user": "root", "password": "", "database": "dbinv5D"}


def get_koneksi(create_db_missing=True):
    try:
        koneksi = mysql.connector.connect(
            host=db_config["host"],
            user=db_config["user"],
            password=db_config["password"],
        )

        if koneksi.is_connected():
            cursor = koneksi.cursor()
            if create_db_missing:
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_config['database']}")
            cursor.close()
            koneksi.close()

        koneksi = mysql.connector.connect(**db_config)
        return koneksi

    except errors as e:
        messagebox.showerror("Koneksi database gagal", f"terjadi error koneksi: {e}")


# Koneksi table
def init_db():
    koneksi = get_koneksi()
    if not koneksi:
        return

    try:
        cursor = koneksi.cursor()
        cursor.execute(""" 
                       CREATE TABLE IF NOT EXISTS databarang(id INT AUTO_INCREMENT PRIMARY KEY, 
                       kode VARCHAR(8),
                       nama VARCHAR(50),
                       satuan VARCHAR(10),
                       aktif BOOLEAN,
                       hapus BOOLEAN)
                       """)
        koneksi.commit()
    except errors as e:
        messagebox.showerror("Database error", f"gagal membuat tabel: {e}")
    finally:
        cursor.close()
        koneksi.close()


def simpandata(data):
    koneksi = get_koneksi()
    if not koneksi:
        return False

    try:
        cursor = koneksi.cursor()
        sql = """INSERT INTO databarang(kode, nama, satuan)
                VALUES (%s, %s, %s)"""
        cursor.execute(sql, data)
        koneksi.commit()
        return True
    except errors as e:
        messagebox.showerror("Tambah data gagal", f"Gagal menambahkan data: {e}")
    finally:
        cursor.close()
        koneksi.close()


class Aplikasi:
    def __init__(self, root):
        self.root = root
        self.root.title("Penjualan")
        self.root.geometry("900x600")
        self.root.resizable(False, False)

        self.var_id = tk.StringVar()
        self.var_kodebarang = tk.StringVar()
        self.var_namabarang = tk.StringVar()
        self.var_satuan = tk.StringVar()

        self.build_ui()

    def build_ui(self):
        frm = ttk.LabelFrame(self.root, text="Form Data Barang")
        frm.place(x=10, y=10, width=800, height=220)

        ttk.Label(frm, text="kode: ").place(x=10, y=10)
        ttk.Entry(frm, textvariable=self.var_kodebarang, width=20).place(x=110, y=10)

        ttk.Label(frm, text="nama: ").place(x=10, y=40)
        ttk.Entry(frm, textvariable=self.var_namabarang, width=20).place(x=110, y=40)

        ttk.Label(frm, text="satuan: ").place(x=10, y=70)
        ttk.Entry(frm, textvariable=self.var_satuan, width=20).place(x=110, y=70)

        ttk.Button(frm, text="Tambah Data", command=self.on_simpan).place(x=10, y=120)

    def on_simpan(self):
        kode = self.var_kodebarang.get().strip()
        nama = self.var_namabarang.get().strip()
        satuan = self.var_satuan.get().strip()

        sukses = simpandata((kode, nama, satuan))
        if sukses:
            messagebox.showinfo("Simpan Barang", "Data berhasil disimpan")


if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = Aplikasi(root)
    root.mainloop()
