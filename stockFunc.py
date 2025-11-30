import tkinter as tk
from tkinter import ttk, messagebox
from mysql.connector import Error
from configDB import koneksi

class StockFunc:
    def __init__(self, app):
        self.app = app
    
    def tampil_stock(self):
        konek = koneksi()
        if not konek:
            return
        
        try:
            cur = konek.cursor()
            sql = """
                SELECT d.kode, d.nama, d.satuan, IFNULL(s.jumlah, 0)
                FROM databarang d
                LEFT JOIN stock s ON d.kode = s.kode
                WHERE d.hapus = 0 AND d.aktif = 1
            """
            cur.execute(sql)
            hasil = cur.fetchall()

            # kosongkan tabel
            for item in self.tree_stock.get_children():
                self.tree_stock.delete(item)

            # masukkan data
            for row in hasil:
                self.tree_stock.insert("", "end", values=row)

        except Error as e:
            messagebox.showerror("Gagal menampilkan stok", f"Database Error: {e}")

        finally:
            cur.close()
            konek.close()

    # ====================== FITUR CARI ======================
    def cari_stock(self):
        keyword = self.entry_cari.get().strip()

        konek = koneksi()
        if not konek:
            return

        try:
            cur = konek.cursor()
            sql = """
                SELECT d.kode, d.nama, d.satuan, IFNULL(s.jumlah, 0)
                FROM databarang d
                LEFT JOIN stock s ON d.kode = s.kode
                WHERE d.hapus = 0 AND d.aktif = 1
                AND (d.kode LIKE %s OR d.nama LIKE %s)
            """
            param = (f"%{keyword}%", f"%{keyword}%")
            cur.execute(sql, param)
            hasil = cur.fetchall()

            # kosongkan tabel
            for item in self.tree_stock.get_children():
                self.tree_stock.delete(item)

            # masukkan data
            for row in hasil:
                self.tree_stock.insert("", "end", values=row)

        except Error as e:
            messagebox.showerror("Gagal mencari data", f"Database Error: {e}")

        finally:
            cur.close()
            konek.close()


    def stock(self):
        self.app.clear_frame()

        tk.Label(
            self.app.main_frame,
            text="Daftar Stok Barang",
            font=("Times New Roman", 16, "bold"),
            bg="#aaffcc"
        ).pack(pady=10, fill="x")

        # ================= FORM CARI =================
        frame_cari = tk.Frame(self.app.main_frame, bg="#aaffcc")
        frame_cari.pack(pady=5)

        tk.Label(frame_cari, text="Cari (Kode / Nama):", font=("Arial", 11), bg="#aaffcc")\
            .pack(side="left", padx=5)

        self.entry_cari = tk.Entry(frame_cari, width=30)
        self.entry_cari.pack(side="left", padx=5)

        tk.Button(
            frame_cari,
            text="Cari",
            bg="orange",
            command=self.cari_stock
        ).pack(side="left", padx=5)

        tk.Button(
            frame_cari,
            text="Reset",
            bg="lightgreen",
            command=self.tampil_stock
        ).pack(side="left", padx=5)

        # ================= TABLE =================
        frame_table = tk.Frame(self.app.main_frame, bg="#fff")
        frame_table.pack(fill="both", expand=True, padx=20, pady=10)

        kolom = ("kode", "nama", "satuan", "jumlah")
        self.tree_stock = ttk.Treeview(frame_table, columns=kolom, show="headings")

        for col, title in zip(kolom, ["Kode Barang", "Nama Barang", "Satuan", "Jumlah"]):
            self.tree_stock.heading(col, text=title)

        self.tree_stock.column("kode", width=150)
        self.tree_stock.column("nama", width=250)
        self.tree_stock.column("satuan", width=100, anchor="center")
        self.tree_stock.column("jumlah", width=100, anchor="center")

        self.tree_stock.pack(fill="both", expand=True)

        tk.Button(
            self.app.main_frame,
            text="Refresh Data",
            bg="lightblue",
            width=15,
            command=self.tampil_stock
        ).pack(pady=10)

        # load pertama kali
        self.tampil_stock()
