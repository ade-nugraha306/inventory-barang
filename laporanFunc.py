import tkinter as tk
from tkinter import ttk, messagebox
from mysql.connector import Error
from configDB import koneksi
from exportToCsv import ExportCsv

class LaporanFunc:
    def __init__(self, app):
        self.app = app
        self.exports = ExportCsv(app)

    def laporan(self):
        self.app.clear_frame()
        tk.Label(
            self.app.main_frame,
            text="Menu Laporan",
            font=("Times New Roman", 16, "bold"),
            bg="#d9d2e9"
        ).pack(pady=10, fill="x")

        frame = tk.Frame(self.app.main_frame, bg="#fff", bd=2, relief="ridge")
        frame.pack(pady=30, padx=40)

        tk.Button(frame, text="Laporan Penjualan", width=30, bg="#b6d7a8", command=self.lapjual).grid(row=0, column=0, pady=10)
        tk.Button(frame, text="Laporan Pembelian", width=30, bg="#a4c2f4", command=self.lapbeli).grid(row=1, column=0, pady=10)
        tk.Button(frame, text="Detail Penjualan", width=30, bg="#ffe599", command=self.lapdetailjual).grid(row=2, column=0, pady=10)
        tk.Button(frame, text="Detail Pembelian", width=30, bg="#f9cb9c", command=self.lapdetailbeli).grid(row=3, column=0, pady=10)
        tk.Button(frame, text="Inventori Stok Barang", width=30, bg="#ead1dc", command=self.inventori).grid(row=4, column=0, pady=10)

    def lapjual(self):
        self.app.clear_frame()
        tk.Label(
            self.app.main_frame, text="Laporan Penjualan",
            font=("Times New Roman", 16, "bold"), bg="#fce5cd"
        ).pack(pady=10, fill="x")

        frame = tk.Frame(self.app.main_frame, bg="#fff")
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        kolom = ("nota", "tanggal", "barang", "grand_total_jual")
        tree = ttk.Treeview(frame, columns=kolom, show="headings")
        for k in kolom:
            tree.heading(k, text=k.capitalize())
            tree.column(k, width=220, anchor="center")
        tree.pack(fill="both", expand=True)

        data = []
        konek = koneksi()
        if not konek: return

        try:
            cur = konek.cursor()
            cur.execute("""
                SELECT 
                    p.nota,
                    p.tanggal,
                    GROUP_CONCAT(CONCAT(d.kode, ' - ', b.nama, ' (', d.jumlah, ')') SEPARATOR ', ') AS barang,
                    p.grand_total_jual
                FROM penjualan p
                JOIN detail_jual d ON p.nota = d.nota
                JOIN databarang b ON d.kode = b.kode
                GROUP BY p.nota, p.tanggal, p.grand_total_jual
                ORDER BY p.id DESC
            """)
            data = cur.fetchall()
            for row in data:
                tree.insert("", "end", values=row)

        except Error as e:
            messagebox.showerror("Error!", f"Gagal memuat laporan penjualan: {e}")
        finally:
            cur.close()
            konek.close()

        tk.Button(
            self.app.main_frame,
            text="Export to CSV",
            bg="#b6d7a8",
            command=lambda: self.exports.export_to_csv(data, kolom, "laporan_penjualan.csv")
        ).pack(pady=10)


    def lapbeli(self):
        self.app.clear_frame()
        tk.Label(
            self.app.main_frame, text="Laporan Pembelian",
            font=("Times New Roman", 16, "bold"), bg="#c9daf8"
        ).pack(pady=10, fill="x")

        frame = tk.Frame(self.app.main_frame, bg="#fff")
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        kolom = ("faktur", "tanggal", "barang", "grand_total_beli")
        tree = ttk.Treeview(frame, columns=kolom, show="headings")
        for k in kolom:
            tree.heading(k, text=k.capitalize())
            tree.column(k, width=220, anchor="center")
        tree.pack(fill="both", expand=True)

        data = []
        konek = koneksi()
        if not konek: return
        try:
            cur = konek.cursor()
            cur.execute("""
                SELECT 
                    p.faktur,
                    p.tanggal,
                    GROUP_CONCAT(CONCAT(d.kode, ' - ', b.nama) SEPARATOR ', ') AS barang,
                    p.grand_total_beli
                FROM pembelian p
                JOIN detail_beli d ON p.faktur = d.faktur
                JOIN databarang b ON d.kode = b.kode
                GROUP BY p.faktur, p.tanggal, p.grand_total_beli
                ORDER BY p.id DESC
            """)
            data = cur.fetchall()
            for row in data:
                tree.insert("", "end", values=row)
        except Error as e:
            messagebox.showerror("Error!", f"Gagal memuat laporan pembelian: {e}")
        finally:
            cur.close()
            konek.close()

        tk.Button(
            self.app.main_frame,
            text="Export to CSV",
            bg="#b6d7a8",
            command=lambda: self.exports.export_to_csv(data, kolom, "laporan_pembelian.csv")
        ).pack(pady=10)

    def lapdetailjual(self):
        self.app.clear_frame()
        tk.Label(
            self.app.main_frame, text="Laporan Detail Penjualan",
            font=("Times New Roman", 16, "bold"), bg="#f9cb9c"
        ).pack(pady=10, fill="x")

        frame = tk.Frame(self.app.main_frame, bg="#fff")
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        kolom = ("nota", "tanggal", "kode", "nama", "jumlah", "harga_jual", "total_harga")
        tree = ttk.Treeview(frame, columns=kolom, show="headings")
        for k in kolom:
            tree.heading(k, text=k.capitalize())
            tree.column(k, width=130, anchor="center")
        tree.pack(fill="both", expand=True)

        data = []
        konek = koneksi()
        if not konek: return

        try:
            cur = konek.cursor()
            cur.execute("""
                SELECT 
                    d.nota,
                    p.tanggal,
                    d.kode,
                    b.nama,
                    d.jumlah,
                    d.harga_jual,
                    d.total_harga
                FROM detail_jual d
                JOIN penjualan p ON d.nota = p.nota
                JOIN databarang b ON d.kode = b.kode
                ORDER BY d.id DESC
            """)
            data = cur.fetchall()
            for row in data:
                tree.insert("", "end", values=row)

        except Error as e:
            messagebox.showerror("Error!", f"Gagal memuat detail penjualan: {e}")
        finally:
            cur.close()
            konek.close()

        tk.Button(
            self.app.main_frame,
            text="Export to CSV",
            bg="#b6d7a8",
            command=lambda: self.exports.export_to_csv(data, kolom, "laporan_detail_penjualan.csv")
        ).pack(pady=10)


    def lapdetailbeli(self):
        self.app.clear_frame()
        tk.Label(self.app.main_frame, text="Laporan Detail Pembelian", font=("Times New Roman", 16, "bold"), bg="#d9ead3").pack(pady=10, fill="x")

        frame = tk.Frame(self.app.main_frame, bg="#fff")
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        kolom = ("faktur", "tanggal", "kode", "nama", "jumlah", "harga_beli", "total_harga")
        tree = ttk.Treeview(frame, columns=kolom, show="headings")
        for k in kolom:
            tree.heading(k, text=k.capitalize())
            tree.column(k, width=120, anchor="center")
        tree.pack(fill="both", expand=True)

        data = []
        konek = koneksi()
        if not konek: return
        try:
            cur = konek.cursor()
            cur.execute("""
                SELECT d.faktur, p.tanggal, d.kode, b.nama, d.jumlah, d.harga_beli, d.total_harga
                FROM detail_beli d
                JOIN pembelian p ON d.faktur = p.faktur
                JOIN databarang b ON d.kode = b.kode
                ORDER BY d.id DESC;
            """)
            data = cur.fetchall()
            for row in data:
                tree.insert("", "end", values=row)
        except Error as e:
            messagebox.showerror("Error!", f"Gagal memuat detail pembelian: {e}")
        finally:
            cur.close()
            konek.close()

        tk.Button(
            self.app.main_frame,
            text="Export to CSV",
            bg="#b6d7a8",
            command=lambda: self.exports.export_to_csv(data, kolom, "laporan_detail_pembelian.csv")
        ).pack(pady=10)

    def inventori(self):
        self.app.clear_frame()
        tk.Label(self.app.main_frame, text="Inventori Barang", font=("Times New Roman", 16, "bold"), bg="#ead1dc").pack(pady=10, fill="x")
    
        frame = tk.Frame(self.app.main_frame, bg="#fff")
        frame.pack(fill="both", expand=True, padx=20, pady=10)
    
        kolom = ("kode", "nama", "jumlah")
        tree = ttk.Treeview(frame, columns=kolom, show="headings")
        for k in kolom:
            tree.heading(k, text=k.capitalize())
            tree.column(k, width=200, anchor="center")
        tree.pack(fill="both", expand=True)
    
        data = []
        konek = koneksi()
        if not konek: return
        try:
            cur = konek.cursor()
            cur.execute("""
                SELECT d.kode, d.nama, IFNULL(s.jumlah,0)
                FROM databarang d
                LEFT JOIN stock s ON d.kode = s.kode
                WHERE d.hapus=0 AND d.aktif=1
                ORDER BY d.kode ASC
            """)
            data = cur.fetchall()
            for row in data:
                tree.insert("", "end", values=row)
        except Error as e:
            messagebox.showerror("Error!", f"Gagal memuat inventori: {e}")
        finally:
            cur.close()
            konek.close()
    
        tk.Button(
            self.app.main_frame,
            text="Export to CSV",
            bg="#b6d7a8",
            command=lambda: self.exports.export_to_csv(data, kolom, "inventori.csv")
        ).pack(pady=10)