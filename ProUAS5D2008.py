import tkinter as tk
import mysql.connector
import pandas as pd
from mysql.connector import DatabaseError, Error, connect
from tkinter import ttk, messagebox, filedialog
from configDB import db_config

def koneksi(create_db_missing=True):
    try:
        konek = mysql.connector.connect(
            host=db_config["host"],
            user=db_config["user"],
            password=db_config["password"],
        )

        if konek.is_connected():
            cur = konek.cursor()
            if create_db_missing:
                cur.execute(f"CREATE DATABASE IF NOT EXISTS {db_config['database']}")
                cur.close()
                konek.close()

        konek = mysql.connector.connect(**db_config)
        return konek

    except Error as e:
        messagebox.showerror(
            "Koneksi ke server MySQL gagal", f"Terjadi Koneksi Error {e}"
        )

def init_db():
    konek = koneksi()
    if not konek:
        return
    try:
        cur = konek.cursor()
        
        # Tabel Databarang
        cur.execute("""
            CREATE TABLE IF NOT EXISTS databarang (
                id INT AUTO_INCREMENT PRIMARY KEY,
                kode VARCHAR(15) UNIQUE,
                nama VARCHAR(50),
                satuan VARCHAR(10),
                aktif BOOLEAN,
                hapus BOOLEAN
            )
        """)

        # Tabel Stock
        cur.execute("""
            CREATE TABLE IF NOT EXISTS stock (
                id INT AUTO_INCREMENT PRIMARY KEY,
                kode VARCHAR(15) UNIQUE,
                jumlah INT DEFAULT 0,
                FOREIGN KEY (kode) REFERENCES databarang (kode) ON DELETE CASCADE
            )
        """)

        # Tabel Harga
        cur.execute("""
            CREATE TABLE IF NOT EXISTS harga(
                id INT AUTO_INCREMENT PRIMARY KEY,
                kode VARCHAR(15) UNIQUE,
                harga_jual DECIMAL(12, 2),
                harga_beli DECIMAL(12, 2),
                FOREIGN KEY (kode) REFERENCES databarang (kode) ON DELETE CASCADE
            )
        """)

        # Tabel Pembelian
        cur.execute("""
            CREATE TABLE IF NOT EXISTS pembelian(
                id INT AUTO_INCREMENT PRIMARY KEY,
                faktur VARCHAR(20) UNIQUE,
                tanggal DATE, 
                grand_total_beli DECIMAL(12, 2) DEFAULT 0
            )
        """)

        # Tabel Penjualan
        cur.execute("""
            CREATE TABLE IF NOT EXISTS penjualan(
                id INT AUTO_INCREMENT PRIMARY KEY,
                nota VARCHAR(20) UNIQUE,
                tanggal DATE, 
                grand_total_jual DECIMAL(12, 2) DEFAULT 0
            )
        """)

        # Detail Pembelian
        cur.execute("""
            CREATE TABLE IF NOT EXISTS detail_beli(
                id INT AUTO_INCREMENT PRIMARY KEY,
                faktur VARCHAR(20),
                kode VARCHAR(15),
                jumlah INT,
                harga_beli DECIMAL(12, 2),
                total_harga DECIMAL(12, 2),
                FOREIGN KEY (faktur) REFERENCES pembelian(faktur) ON DELETE CASCADE,
                FOREIGN KEY (kode) REFERENCES databarang(kode)
            )
        """)

        # Detail Penjualan
        cur.execute("""
            CREATE TABLE IF NOT EXISTS detail_jual(
                id INT AUTO_INCREMENT PRIMARY KEY,
                nota VARCHAR(20),
                kode VARCHAR(15),
                jumlah INT,
                harga_jual DECIMAL(12, 2),
                total_harga DECIMAL(12, 2),
                FOREIGN KEY (nota) REFERENCES penjualan(nota) ON DELETE CASCADE,
                FOREIGN KEY (kode) REFERENCES databarang(kode)
            )
        """)

        konek.commit()

    except Error as e:
        messagebox.showerror("Koneksi ke tabel gagal", f"DatabaseError: {e}")
    finally:
        cur.close()
        konek.close()

def simpandata(data):
    konek = koneksi()
    if not konek:
        return False

    try:
        cur = konek.cursor()
        sql = """INSERT INTO databarang (kode, nama, satuan, aktif, hapus) VALUES (%s, %s, %s, 1, 0)"""
        cur.execute(sql, data)

        sql_stock = """INSERT INTO stock (kode, jumlah) VALUES (%s, 0)"""
        cur.execute(sql_stock, (data[0],))
        
        konek.commit()
        return True

    except Error as e:
        messagebox("Terjadi kesalahan saat menyimpan data", f"Database Error: {e}")

# Desain GUI
class Aplikasi5D:
    def __init__(self, root):
        self.root = root
        self.root.title("Aplikasi Inventori Barang 5D")
        self.root.geometry("1280x720")
        self.root.resizable(False, False)

        menubar = tk.Menu(self.root)

        menu_databarang = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Data Barang", menu=menu_databarang)
        menu_databarang.add_command(
            label="Input Data Barang", command=self.input_barang
        )

        menu_stock = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Stock Barang", menu=menu_stock)
        menu_stock.add_command(label="Cek Stock Barang", command=self.stock)

        menu_harga = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Harga Barang", menu=menu_harga)
        menu_harga.add_command(label="Set Harga Jual", command=self.harga_barang)

        menu_pembelian = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Pembelian", menu=menu_pembelian)
        menu_pembelian.add_command(
            label="Transaksi Pembelian Barang", command=self.pembelian
        )

        menu_penjualan = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Penjualan", menu=menu_penjualan)
        menu_penjualan.add_command(
            label="Transaksi Penjualan Barang", command=self.penjualan
        )

        menu_laporan = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Laporan", menu=menu_laporan)
        menu_laporan.add_command(label="Laporan", command=self.laporan)
        menu_laporan.add_command(label="Pembelian", command=self.lapbeli)
        menu_laporan.add_command(label="Penjualan", command=self.lapjual)
        menu_laporan.add_command(label="Detail Beli", command=self.lapdetailbeli)
        menu_laporan.add_command(label="Detail Jual", command=self.lapdetailjual)
        menu_laporan.add_command(label="Inventory", command=self.inventori)

        menu_exit = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Exit", menu=menu_exit)
        menu_exit.add_command(label="Exit", command=self.root.quit)

        self.main_frame = tk.Frame(self.root, bg="#fff")
        self.main_frame.pack(fill="both", expand=True)

        self.root.config(menu=menubar)

        self.tampil_awal()

    def clear_frame(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def tampil_awal(self):
        label = tk.Label(
            self.main_frame,
            text="Selamat Datang di Aplikasi Inventory Kelas 5D",
            font=("Times New Roman", 24, "bold"),
            fg="#000",
        )
        nim = tk.Label(
            self.main_frame,
            text="NIM: 236152008",
            font=("Times New Roman", 20, "bold"),
            fg="#000",
        )
        nama = tk.Label(
            self.main_frame,
            text="Nama: Ade Nugraha",
            font=("Times New Roman", 20, "bold"),
            fg="#000",
        )
        label.pack(pady=10)
        nim.pack(pady=0)
        nama.pack(pady=0)

    # Koleksi Fungsi
    def input_barang(self):
        self.clear_frame()
        tk.Label(
            self.main_frame,
            text="Form Input Barang",
            font=("Times New Roman", 14, "bold"),
            bg="#c8ff00",
        )

        frame_inBrg = tk.Frame(self.main_frame, bg="#c8ff00", bd=2, relief="ridge")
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
            command=self.clear_frame,
        ).grid(row=4, column=1, padx=5, pady=5, sticky="w")

    def on_simpan(self):
        kode = self.var_kode.get().strip()
        nama = self.var_nama.get().strip()
        satuan = self.var_satuan.get().strip()

        sukses = simpandata((kode, nama, satuan))
        if sukses:
            messagebox.showinfo("Simpan Barang", "Data Berhasil di Simpan")

    def tampil_stock(self):
        konek = koneksi()
        if not konek:
            return False
    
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
            # kosongkan tabel dulu
            for item in self.tree_stock.get_children():
                self.tree_stock.delete(item)
            # masukkan data ke tabel
            for row in hasil:
                self.tree_stock.insert("", "end", values=row)

        except Error as e:
            messagebox.showerror("Gagal menampilkan stok", f"Database Error: {e}")

        finally:
            cur.close()
            konek.close()

    def stock(self):
        self.clear_frame()
        tk.Label(
            self.main_frame,
            text="Daftar Stok Barang",
            font=("Times New Roman", 16, "bold"),
            bg="#aaffcc"
        ).pack(pady=10, fill="x")

        # Frame tabel
        frame_table = tk.Frame(self.main_frame, bg="#fff")
        frame_table.pack(fill="both", expand=True, padx=20, pady=10)

        kolom = ("kode", "nama", "satuan", "jumlah")
        self.tree_stock = ttk.Treeview(frame_table, columns=kolom, show="headings")

        self.tree_stock.heading("kode", text="Kode Barang")
        self.tree_stock.heading("nama", text="Nama Barang")
        self.tree_stock.heading("satuan", text="Satuan")
        self.tree_stock.heading("jumlah", text="Jumlah")

        self.tree_stock.column("kode", width=150)
        self.tree_stock.column("nama", width=250)
        self.tree_stock.column("satuan", width=100, anchor="center")
        self.tree_stock.column("jumlah", width=100, anchor="center")

        self.tree_stock.pack(fill="both", expand=True)

        # Tombol refresh
        tk.Button(
            self.main_frame,
            text="Refresh Data",
            bg="lightblue",
            width=15,
            command=self.tampil_stock
        ).pack(pady=10)

        # tampilkan data pertama kali
        self.tampil_stock()

    def harga_barang(self):
        self.clear_frame()
        tk.Label(
            self.main_frame,
            text="Form Set Harga Jual",
            font=("Times New Roman", 16, "bold"),
            bg="#ffd966"
        ).pack(pady=10, fill="x")

        frame_harga = tk.Frame(self.main_frame, bg="#fff", bd=2, relief="ridge")
        frame_harga.pack(padx=20, pady=20, ipadx=10, ipady=10)

        # Var
        self.var_kode_harga = tk.StringVar()
        self.var_harga_jual = tk.StringVar()
        self.var_harga_beli = tk.StringVar()

        # Label & Input
        tk.Label(frame_harga, text="Pilih Barang", font=("Times New Roman", 12)).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.cmb_barang = ttk.Combobox(frame_harga, width=25, textvariable=self.var_kode_harga, state="readonly")
        self.cmb_barang.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        tk.Label(frame_harga, text="Harga Jual (Rp)", font=("Times New Roman", 12)).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        tk.Entry(frame_harga, width=25, textvariable=self.var_harga_jual).grid(row=1, column=1, padx=5, pady=5, sticky="w")

        # Tombol
        tk.Button(frame_harga, text="Simpan", bg="#a8d08d", width=10, command=self.simpan_harga).grid(row=2, column=1, pady=10, sticky="w")
        tk.Button(frame_harga, text="Batal", bg="#f4b084", width=10, command=self.clear_frame).grid(row=2, column=1, padx=80, pady=10, sticky="w")

        # Table Harga
        frame_table = tk.Frame(self.main_frame, bg="#fff")
        frame_table.pack(fill="both", expand=True, padx=20, pady=10)

        kolom = ("kode", "nama", "harga_beli", "harga_jual")
        self.tree_harga = ttk.Treeview(frame_table, columns=kolom, show="headings")

        self.tree_harga.heading("kode", text="Kode Barang")
        self.tree_harga.heading("nama", text="Nama Barang")
        self.tree_harga.heading("harga_beli", text="Harga Beli (Rp)")
        self.tree_harga.heading("harga_jual", text="Harga Jual (Rp)")

        self.tree_harga.column("kode", width=150)
        self.tree_harga.column("nama", width=250)
        self.tree_harga.column("harga_beli", width=150, anchor="center")
        self.tree_harga.column("harga_jual", width=150, anchor="center")

        self.tree_harga.pack(fill="both", expand=True)

        # load data awal
        self.load_barang()
        self.load_data_harga()

        # event pilih combobox
        self.cmb_barang.bind("<<ComboboxSelected>>", self.on_pilih_barang)
    
    def load_barang(self):
        konek = koneksi()
        if not konek:
            return
        
        try:
            cur = konek.cursor()
            cur.execute("SELECT kode, nama FROM databarang WHERE hapus=0 AND aktif=1")
            barang = cur.fetchall()
            if barang:
                self.cmb_barang["values"] = [f"{row[0]} - {row[1]}" for row in barang]
        except Error as e:
            messagebox.showerror("Error!", f"Gagal mengambil databarang: {e}")
        finally:
            cur.close()
            konek.close()

    def on_pilih_barang(self, event=None):
        kode = self.var_kode_harga.get().split(" - ")[0]
        konek = koneksi()
        if not konek:
            return
        try:
            cur = konek.cursor()
            cur.execute("SELECT harga_jual FROM harga WHERE kode = %s", (kode,))
            hasil = cur.fetchone()
            if hasil:
                self.var_harga_jual.set(str(hasil[0]))
            else:
                self.var_harga_jual.set("")
        except Error as e:
            messagebox.showerror("Error", f"Gagal mengambil harga: {e}")
        finally:
            cur.close()
            konek.close()

    def simpan_harga(self):
        if not self.var_kode_harga.get() or not self.var_harga_jual.get():
            messagebox.showwarning("Warning!", "Silahkan pilih barang dan isi harga jual!")
            return
        
        kode = self.var_kode_harga.get().split(" - ")[0]
        harga_jual = self.var_harga_jual.get()

        konek = koneksi()
        if not konek:
            return
        try:
            cur = konek.cursor()
            cur.execute("SELECT id FROM harga WHERE kode=%s",(kode,))
            exists = cur.fetchone()
            if exists:
                cur.execute("UPDATE harga SET harga_jual=%s WHERE kode=%s", (harga_jual, kode))
            else:
                cur.execute("INSERT INTO harga(kode, harga_jual, harga_beli) VALUES (%s, %s, 0)", (kode, harga_jual))
            konek.commit()
            messagebox.showinfo("Success!", f"Harga jual untuk {kode} Berhasil Disimpan!")
            self.load_data_harga()
        except Error as e:
            messagebox.showerror("Error!", f"Gagal menyimpan harga: {e}")
        finally:
            cur.close()
            konek.close()

    def load_data_harga(self):
        konek = koneksi()
        if not konek:
            return
        try:
            cur = konek.cursor()
            cur.execute("""
                SELECT d.kode, d.nama, 
                    IFNULL(h.harga_beli, 0), 
                    IFNULL(h.harga_jual, 0)
                FROM databarang d
                LEFT JOIN harga h ON d.kode = h.kode
                WHERE d.hapus = 0 AND d.aktif = 1
            """)
            hasil = cur.fetchall()
            for item in self.tree_harga.get_children():
                self.tree_harga.delete(item)
            for row in hasil:
                self.tree_harga.insert("", "end", values=row)
        except Error as e:
            messagebox.showerror("Error!", f"Gagal load data harga: {e}")
        finally:
            cur.close()
            konek.close()

    def pembelian(self):
        self.clear_frame()

        tk.Label(
            self.main_frame,
            text="Transaksi Pembelian Barang",
            font=("Times New Roman", 18, "bold"),
            bg="#d9ead3"
        ).pack(pady=10, fill="x")

        # =============== MASTER FORM PEMBELIAN ===============
        frame_master = tk.Frame(self.main_frame, bg="#fff", bd=2, relief="ridge")
        frame_master.pack(padx=20, pady=10, fill="x")

        # Variabel master
        self.var_faktur_master = tk.StringVar()
        self.var_tanggal_master = tk.StringVar()
        self.var_total_master = tk.StringVar(value="0")

        tk.Label(frame_master, text="Faktur").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        tk.Entry(frame_master, width=20, textvariable=self.var_faktur_master).grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame_master, text="Tanggal (YYYY-MM-DD)").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        tk.Entry(frame_master, width=20, textvariable=self.var_tanggal_master).grid(row=1, column=1, padx=5, pady=5)

        tk.Label(frame_master, text="Grand Total (Rp)").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        tk.Entry(frame_master, width=20, textvariable=self.var_total_master,
                state="readonly").grid(row=2, column=1, padx=5, pady=5)

        tk.Button(
            frame_master, text="Buat Faktur", width=12, bg="#a8d08d",
            command=self.aktifkan_detail
        ).grid(row=3, column=1, pady=10, sticky="w")

        tk.Button(
            frame_master, text="Batal", width=12, bg="#f4b084",
            command=self.clear_frame
        ).grid(row=3, column=1, padx=120, pady=10, sticky="w")

        # =============== DETAIL INPUT =================
        self.frame_detail = tk.Frame(self.main_frame, bg="#fff", bd=2, relief="ridge")
        self.frame_detail.pack(padx=20, pady=10, fill="x")

        # Variabel detail
        self.var_faktur_detail = tk.StringVar()
        self.var_kode_detail = tk.StringVar()
        self.var_nama_detail = tk.StringVar()
        self.var_jumlah_detail = tk.StringVar()
        self.var_harga_detail = tk.StringVar()
        self.var_total_detail = tk.StringVar()

        # Faktur readonly
        tk.Label(self.frame_detail, text="Faktur").grid(row=0, column=0, padx=5, pady=5)
        self.entry_faktur_detail = tk.Entry(
            self.frame_detail, width=20,
            textvariable=self.var_faktur_detail, state="readonly"
        )
        self.entry_faktur_detail.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(self.frame_detail, text="Kode").grid(row=0, column=2, padx=5, pady=5)
        self.cmb_detail = ttk.Combobox(
            self.frame_detail, width=18,
            textvariable=self.var_kode_detail, state="readonly"
        )
        self.cmb_detail.grid(row=0, column=3, padx=5, pady=5)
        self.cmb_detail.bind("<<ComboboxSelected>>", self.on_pilih_barang_detail)

        tk.Label(self.frame_detail, text="Nama").grid(row=0, column=4, padx=5, pady=5)
        tk.Entry(self.frame_detail, width=20,
                textvariable=self.var_nama_detail,
                state="readonly").grid(row=0, column=5, padx=5, pady=5)

        tk.Label(self.frame_detail, text="Jumlah").grid(row=1, column=0, padx=5, pady=5)
        ent_jumlah = tk.Entry(self.frame_detail, width=10, textvariable=self.var_jumlah_detail)
        ent_jumlah.grid(row=1, column=1, padx=5, pady=5)
        ent_jumlah.bind("<KeyRelease>", self.hitung_total_detail)

        tk.Label(self.frame_detail, text="Harga Beli").grid(row=1, column=2, padx=5, pady=5)
        ent_harga = tk.Entry(self.frame_detail, width=15, textvariable=self.var_harga_detail)
        ent_harga.grid(row=1, column=3, padx=5, pady=5)
        ent_harga.bind("<KeyRelease>", self.hitung_total_detail)

        tk.Label(self.frame_detail, text="Total").grid(row=1, column=4, padx=5, pady=5)
        tk.Entry(self.frame_detail, width=20,
                textvariable=self.var_total_detail,
                state="readonly").grid(row=1, column=5, padx=5, pady=5)

        tk.Button(
            self.frame_detail, text="Tambah Data", width=12, bg="#a8d08d",
            command=self.tambah_ke_preview
        ).grid(row=2, column=5, pady=10, sticky="w")

        # =============== TABEL PREVIEW DETAIL ===============
        frame_table = tk.Frame(self.main_frame, bg="#fff")
        frame_table.pack(fill="both", expand=True, padx=20, pady=10)

        kolom = ("faktur", "kode", "nama", "jumlah", "harga", "total")
        self.tree_detail = ttk.Treeview(frame_table, columns=kolom, show="headings")
        for k in kolom:
            self.tree_detail.heading(k, text=k.capitalize())
            self.tree_detail.column(k, width=120, anchor="center")
        self.tree_detail.pack(fill="both", expand=True)

        # Tombol bawah tabel
        btn_frame_bawah = tk.Frame(self.main_frame, bg="#fff")
        btn_frame_bawah.pack(fill="x", padx=20, pady=10)

        btn_hapus = tk.Button(
            btn_frame_bawah, text="Hapus Item", width=12, bg="#f4b084",
            command=self.hapus_item_preview
        )
        btn_hapus.grid(row=0, column=0, padx=10, pady=5)

        btn_simpan = tk.Button(
            btn_frame_bawah, text="Simpan Transaksi", width=15, bg="#6aa84f",
            command=self.simpan_transaksi
        )
        btn_simpan.grid(row=0, column=1, padx=10, pady=5)

        btn_frame_bawah.grid_columnconfigure(0, weight=1)
        btn_frame_bawah.grid_columnconfigure(1, weight=1)

        # matikan form detail dulu
        self.disable_detail_form()

    def aktifkan_detail(self):
        if not self.var_faktur_master.get().strip():
            messagebox.showwarning("Warning", "Masukkan nomor faktur dulu!")
            return

        if not self.var_tanggal_master.get().strip():
            messagebox.showwarning("Warning", "Masukkan tanggal dulu!")
            return

        self.enable_detail_form()


    def simpan_transaksi(self):
        faktur = self.var_faktur_master.get().strip()
        tanggal = self.var_tanggal_master.get().strip()
        items = self.tree_detail.get_children()

        if not faktur or not tanggal:
            messagebox.showwarning("Warning!", "Isi faktur & tanggal dulu!")
            return

        if not items:
            messagebox.showwarning("Warning!", "Tidak ada detail pembelian!")
            return

        konek = koneksi()
        if not konek:
            messagebox.showerror("Error", "Gagal koneksi database!")
            return
            
        try:
            cur = konek.cursor()

            # Cek apakah faktur sudah ada
            cur.execute("SELECT faktur FROM pembelian WHERE faktur=%s", (faktur,))
            exists = cur.fetchone()
            
            if exists:
                messagebox.showwarning("Warning!", f"Faktur {faktur} sudah ada! Gunakan nomor faktur lain.")
                return
            
            # Insert header pembelian
            cur.execute("""
                INSERT INTO pembelian(faktur, tanggal, grand_total_beli)
                VALUES (%s, %s, 0)
            """, (faktur, tanggal))

            grand_total = 0

            # Insert semua detail
            for item in items:
                fak, kode, nama, jumlah, harga, total = self.tree_detail.item(item, "values")
                jumlah = int(jumlah)
                harga = float(harga)
                total = float(total)

                # Insert detail pembelian
                cur.execute("""
                    INSERT INTO detail_beli(faktur, kode, jumlah, harga_beli, total_harga)
                    VALUES (%s, %s, %s, %s, %s)
                """, (faktur, kode, jumlah, harga, total))

                grand_total += total

                # Update stok
                cur.execute("SELECT jumlah FROM stock WHERE kode=%s", (kode,))
                stok = cur.fetchone()
                if stok:
                    new_stock = stok[0] + jumlah
                    cur.execute("UPDATE stock SET jumlah=%s WHERE kode=%s", (new_stock, kode))
                else:
                    cur.execute("INSERT INTO stock(kode, jumlah) VALUES (%s, %s)", (kode, jumlah))

                # Update harga beli terakhir di tabel harga
                cur.execute("SELECT id FROM harga WHERE kode=%s", (kode,))
                harga_exists = cur.fetchone()
                if harga_exists:
                    cur.execute("UPDATE harga SET harga_beli=%s WHERE kode=%s", (harga, kode))
                else:
                    cur.execute("INSERT INTO harga(kode, harga_beli, harga_jual) VALUES (%s, %s, 0)", (kode, harga))

            # Update grand total di header
            cur.execute("""
                UPDATE pembelian SET grand_total_beli=%s WHERE faktur=%s
            """, (grand_total, faktur))

            konek.commit()
            messagebox.showinfo("Sukses ✅", f"Transaksi pembelian {faktur} berhasil disimpan!\nTotal: Rp {grand_total:,.2f}")

            # Reset UI
            self.pembelian()

        except Error as e:
            konek.rollback()
            messagebox.showerror("DB Error", f"Gagal menyimpan transaksi:\n{str(e)}")
        finally:
            if cur:
                cur.close()
            if konek:
                konek.close()


    def disable_detail_form(self):
        # nonaktifkan input detail (dipanggil sebelum faktur dibuat)
        for child in self.frame_detail.winfo_children():
            if isinstance(child, (tk.Entry, ttk.Combobox, tk.Button)):
                child.configure(state="disabled")

    def enable_detail_form(self):
        for child in self.frame_detail.winfo_children():
            if isinstance(child, (tk.Entry, ttk.Combobox, tk.Button)):
                child.configure(state="normal")

        # Faktur detail tetap readonly
        self.entry_faktur_detail.configure(state="readonly")

        # Set faktur dari master
        self.var_faktur_detail.set(self.var_faktur_master.get())

        # Setelah aktif, load combobox barang
        self.load_barang_detail()


    def tambah_ke_preview(self):
        faktur = self.var_faktur_detail.get()
        kode = self.var_kode_detail.get()
        nama = self.var_nama_detail.get()
        jumlah = self.var_jumlah_detail.get()
        harga = self.var_harga_detail.get()
        total = self.var_total_detail.get()

        if not faktur or not kode or not jumlah or not harga or not total:
            messagebox.showwarning("Warning!", "Lengkapi data detail pembelian!")
            return

        kode = kode.split(" - ")[0]

        self.tree_detail.insert("", "end", values=(faktur, kode, nama, jumlah, harga, total))

        # reset input
        self.var_kode_detail.set("")
        self.var_nama_detail.set("")
        self.var_jumlah_detail.set("")
        self.var_harga_detail.set("")
        self.var_total_detail.set("")
        self.cmb_detail.focus()

        self.update_grand_total()

    def update_grand_total(self):
        total = 0
        for item in self.tree_detail.get_children():
            row = self.tree_detail.item(item, "values")
            total += float(row[5])
        self.var_total_master.set(str(total))


    def hapus_item_preview(self):
        selected = self.tree_detail.selection()
        if not selected:
            messagebox.showwarning("Warning", "Pilih item dahulu!")
            return

        for item in selected:
            self.tree_detail.delete(item)

        self.update_grand_total()


    def load_barang_detail(self):
        konek = koneksi()
        if not konek:
            return

        try:
            cur = konek.cursor()
            cur.execute("""
                SELECT d.kode, d.nama, IFNULL(h.harga_beli, 0)
                FROM databarang d
                LEFT JOIN harga h ON d.kode = h.kode
                WHERE d.hapus = 0 AND d.aktif = 1
            """)
            rows = cur.fetchall()

            self.map_barang = {}
            daftar = []
            for kode, nama, harga in rows:
                daftar.append(f"{kode} - {nama}")
                self.map_barang[kode] = (nama, float(harga or 0))

            self.cmb_detail["values"] = daftar

        except Error as e:
            messagebox.showerror("DB Error", str(e))
        finally:
            cur.close()
            konek.close()

    def on_pilih_barang_detail(self, event=None):
        try:
            kode = self.var_kode_detail.get().split(" - ")[0]
            nama, harga = self.map_barang.get(kode, ("", 0))
            self.var_nama_detail.set(nama)
            if harga > 0:
                self.var_harga_detail.set(str(harga))
            self.hitung_total_detail()
        except:
            pass

    def hitung_total_detail(self, event=None):
        try:
            jml = int(self.var_jumlah_detail.get())
            harga = float(self.var_harga_detail.get())
            self.var_total_detail.set(str(jml * harga))
        except:
            self.var_total_detail.set("")

    def penjualan(self):
        self.clear_frame()

        tk.Label(
            self.main_frame,
            text="Transaksi Penjualan Barang",
            font=("Times New Roman", 18, "bold"),
            bg="#f4cccc"
        ).pack(pady=10, fill="x")

        # =============== MASTER FORM PENJUALAN ===============
        frame_master = tk.Frame(self.main_frame, bg="#fff", bd=2, relief="ridge")
        frame_master.pack(padx=20, pady=10, fill="x")

        self.var_nota_master = tk.StringVar()
        self.var_tanggal_jual = tk.StringVar()
        self.var_total_jual = tk.StringVar(value="0")

        tk.Label(frame_master, text="Nota").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        tk.Entry(frame_master, width=20, textvariable=self.var_nota_master).grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame_master, text="Tanggal (YYYY-MM-DD)").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        tk.Entry(frame_master, width=20, textvariable=self.var_tanggal_jual).grid(row=1, column=1, padx=5, pady=5)

        tk.Label(frame_master, text="Grand Total (Rp)").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        tk.Entry(frame_master, width=20, textvariable=self.var_total_jual,
                state="readonly").grid(row=2, column=1, padx=5, pady=5)

        tk.Button(
            frame_master, text="Buat Nota", width=12, bg="#a8d08d",
            command=self.aktifkan_detail_penjualan
        ).grid(row=3, column=1, pady=10, sticky="w")

        tk.Button(
            frame_master, text="Batal", width=12, bg="#f4b084",
            command=self.clear_frame
        ).grid(row=3, column=1, padx=120, pady=10, sticky="w")


        # =============== DETAIL INPUT =================
        self.frame_detail_jual = tk.Frame(self.main_frame, bg="#fff", bd=2, relief="ridge")
        self.frame_detail_jual.pack(padx=20, pady=10, fill="x")

        self.var_nota_detail = tk.StringVar()
        self.var_kode_jual = tk.StringVar()
        self.var_nama_jual = tk.StringVar()
        self.var_jumlah_jual = tk.StringVar()
        self.var_harga_jual = tk.StringVar()
        self.var_total_item_jual = tk.StringVar()

        tk.Label(self.frame_detail_jual, text="Nota").grid(row=0, column=0, padx=5, pady=5)
        self.entry_nota_detail = tk.Entry(
            self.frame_detail_jual, width=20,
            textvariable=self.var_nota_detail, state="readonly"
        )
        self.entry_nota_detail.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(self.frame_detail_jual, text="Kode").grid(row=0, column=2, padx=5, pady=5)
        self.cmb_jual = ttk.Combobox(
            self.frame_detail_jual, width=18,
            textvariable=self.var_kode_jual, state="readonly"
        )
        self.cmb_jual.grid(row=0, column=3, padx=5, pady=5)
        self.cmb_jual.bind("<<ComboboxSelected>>", self.on_pilih_barang_jual)

        tk.Label(self.frame_detail_jual, text="Nama").grid(row=0, column=4, padx=5, pady=5)
        tk.Entry(self.frame_detail_jual, width=20,
                textvariable=self.var_nama_jual,
                state="readonly").grid(row=0, column=5, padx=5, pady=5)

        tk.Label(self.frame_detail_jual, text="Jumlah").grid(row=1, column=0, padx=5, pady=5)
        ent_jumlah = tk.Entry(self.frame_detail_jual, width=10, textvariable=self.var_jumlah_jual)
        ent_jumlah.grid(row=1, column=1, padx=5, pady=5)
        ent_jumlah.bind("<KeyRelease>", self.hitung_total_jual)

        tk.Label(self.frame_detail_jual, text="Harga Jual").grid(row=1, column=2, padx=5, pady=5)
        ent_harga = tk.Entry(self.frame_detail_jual, width=15, textvariable=self.var_harga_jual)
        ent_harga.grid(row=1, column=3, padx=5, pady=5)
        ent_harga.bind("<KeyRelease>", self.hitung_total_jual)

        tk.Label(self.frame_detail_jual, text="Total").grid(row=1, column=4, padx=5, pady=5)
        tk.Entry(self.frame_detail_jual, width=20,
                textvariable=self.var_total_item_jual,
                state="readonly").grid(row=1, column=5, padx=5, pady=5)

        tk.Button(
            self.frame_detail_jual, text="Tambah Item", width=12, bg="#a8d08d",
            command=self.tambah_ke_preview_jual
        ).grid(row=2, column=5, pady=10, sticky="w")

        # =============== TABEL PREVIEW DETAIL ===============
        frame_table = tk.Frame(self.main_frame, bg="#fff")
        frame_table.pack(fill="both", expand=True, padx=20, pady=10)

        kolom = ("nota", "kode", "nama", "jumlah", "harga", "total")
        self.tree_jual = ttk.Treeview(frame_table, columns=kolom, show="headings")
        for k in kolom:
            self.tree_jual.heading(k, text=k.capitalize())
            self.tree_jual.column(k, width=120, anchor="center")
        self.tree_jual.pack(fill="both", expand=True)

        # Tombol bawah tabel
        btn_frame = tk.Frame(self.main_frame, bg="#fff")
        btn_frame.pack(fill="x", padx=20, pady=10)

        tk.Button(
            btn_frame, text="Hapus Item", width=12, bg="#f4b084",
            command=self.hapus_item_preview_jual
        ).pack(side="left")

        tk.Button(
            btn_frame, text="Simpan Transaksi", width=15, bg="#6aa84f",
            command=self.simpan_transaksi_penjualan
        ).pack(side="right")

        self.disable_detail_form_penjualan()


    # =====================================================
    # utility: enable/disable form detail
    # =====================================================

    def disable_detail_form_penjualan(self):
        for child in self.frame_detail_jual.winfo_children():
            if isinstance(child, (tk.Entry, ttk.Combobox, tk.Button)):
                child.configure(state="disabled")

    def enable_detail_form_penjualan(self):
        for child in self.frame_detail_jual.winfo_children():
            if isinstance(child, (tk.Entry, ttk.Combobox, tk.Button)):
                child.configure(state="normal")

        self.entry_nota_detail.configure(state="readonly")
        self.var_nota_detail.set(self.var_nota_master.get())
        self.load_barang_penjualan()


    def aktifkan_detail_penjualan(self):
        if not self.var_nota_master.get().strip():
            messagebox.showwarning("Warning", "Masukkan nomor nota dulu!")
            return

        if not self.var_tanggal_jual.get().strip():
            messagebox.showwarning("Warning", "Masukkan tanggal dulu!")
            return

        self.enable_detail_form_penjualan()


    # =====================================================
    # load barang yang punya stok + harga jual
    # =====================================================

    def load_barang_penjualan(self):
        konek = koneksi()
        if not konek:
            return
        try:
            cur = konek.cursor()
            cur.execute("""
                SELECT d.kode, d.nama, IFNULL(h.harga_jual, 0), s.jumlah
                FROM databarang d
                LEFT JOIN harga h ON d.kode = h.kode
                JOIN stock s ON d.kode = s.kode
                WHERE d.hapus = 0 AND d.aktif = 1 AND s.jumlah > 0
            """)
            rows = cur.fetchall()

            self.map_jual = {}
            daftar = []
            for kode, nama, harga, stok in rows:
                daftar.append(f"{kode} - {nama} (stok: {stok})")
                self.map_jual[kode] = (nama, float(harga or 0))

            self.cmb_jual["values"] = daftar
        finally:
            cur.close()
            konek.close()


    # =====================================================
    # event pilih barang
    # =====================================================

    def on_pilih_barang_jual(self, event=None):
        kode = self.var_kode_jual.get().split(" - ")[0]
        nama, harga = self.map_jual.get(kode, ("", 0))
        self.var_nama_jual.set(nama)
        self.var_harga_jual.set(str(harga))
        self.hitung_total_jual()


    # =====================================================
    # hitung total per item
    # =====================================================

    def hitung_total_jual(self, event=None):
        try:
            j = int(self.var_jumlah_jual.get())
            h = float(self.var_harga_jual.get())
            self.var_total_item_jual.set(str(j * h))
        except:
            self.var_total_item_jual.set("")


    # =====================================================
    # tambah item ke preview
    # =====================================================

    def tambah_ke_preview_jual(self):
        nota = self.var_nota_detail.get()
        kode = self.var_kode_jual.get()
        nama = self.var_nama_jual.get()
        jumlah = self.var_jumlah_jual.get()
        harga = self.var_harga_jual.get()
        total = self.var_total_item_jual.get()

        if not nota or not kode or not jumlah or not harga or not total:
            messagebox.showwarning("Warning!", "Lengkapi data barang!")
            return

        kode = kode.split(" - ")[0]

        # validasi stok available sebelum masuk preview
        konek = koneksi()
        cur = konek.cursor()
        cur.execute("SELECT jumlah FROM stock WHERE kode=%s", (kode,))
        stok = cur.fetchone()
        cur.close()
        konek.close()

        if not stok or stok[0] < int(jumlah):
            messagebox.showwarning("Stok Tidak Cukup", f"Stok {kode} hanya {stok[0]} unit!")
            return

        self.tree_jual.insert("", "end", values=(nota, kode, nama, jumlah, harga, total))

        self.var_kode_jual.set("")
        self.var_nama_jual.set("")
        self.var_jumlah_jual.set("")
        self.var_harga_jual.set("")
        self.var_total_item_jual.set("")
        self.cmb_jual.focus()

        self.update_grand_total_penjualan()


    # =====================================================
    # hapus dari preview
    # =====================================================

    def hapus_item_preview_jual(self):
        selected = self.tree_jual.selection()
        if not selected:
            messagebox.showwarning("Warning", "Pilih item dulu!")
            return

        for item in selected:
            self.tree_jual.delete(item)

        self.update_grand_total_penjualan()


    # =====================================================
    # hitung grand total nota
    # =====================================================

    def update_grand_total_penjualan(self):
        total = 0
        for item in self.tree_jual.get_children():
            total += float(self.tree_jual.item(item, "values")[5])
        self.var_total_jual.set(str(total))


    # =====================================================
    # SIMPAN TRANSAKSI KE DATABASE ✅
    # =====================================================

    def simpan_transaksi_penjualan(self):
        nota = self.var_nota_master.get()
        tanggal = self.var_tanggal_jual.get()
        items = self.tree_jual.get_children()

        if not nota or not tanggal:
            messagebox.showwarning("Warning!", "Isi nota & tanggal dulu!")
            return

        if not items:
            messagebox.showwarning("Warning!", "Belum ada item penjualan!")
            return

        konek = koneksi()
        try:
            cur = konek.cursor()

            cur.execute("SELECT nota FROM penjualan WHERE nota=%s", (nota,))
            exists = cur.fetchone()
            if not exists:
                cur.execute("""
                    INSERT INTO penjualan(nota, tanggal, grand_total_jual)
                    VALUES (%s, %s, 0)
                """, (nota, tanggal))

            grand_total = 0

            for item in items:
                note, kode, nama, jumlah, harga, total = self.tree_jual.item(item, "values")
                jumlah = int(jumlah)
                harga = float(harga)
                total = float(total)

                cur.execute("SELECT jumlah FROM stock WHERE kode=%s", (kode,))
                stok = cur.fetchone()
                if not stok or stok[0] < jumlah:
                    messagebox.showwarning("Stok Kurang", f"Stok {kode} hanya {stok[0]} unit!")
                    konek.rollback()
                    return

                cur.execute("""
                    INSERT INTO detail_jual(nota, kode, jumlah, harga_jual, total_harga)
                    VALUES (%s, %s, %s, %s, %s)
                """, (nota, kode, jumlah, harga, total))

                grand_total += total

                cur.execute("UPDATE stock SET jumlah = jumlah - %s WHERE kode=%s", (jumlah, kode))

            cur.execute("UPDATE penjualan SET grand_total_jual=%s WHERE nota=%s", (grand_total, nota))

            konek.commit()
            messagebox.showinfo("Sukses ✅", f"Transaksi penjualan {nota} berhasil disimpan")

            self.penjualan()

        except Error as e:
            konek.rollback()
            messagebox.showerror("DB Error", str(e))
        finally:
            cur.close()
            konek.close()

    def laporan(self):
        self.clear_frame()
        tk.Label(
            self.main_frame,
            text="Menu Laporan",
            font=("Times New Roman", 16, "bold"),
            bg="#d9d2e9"
        ).pack(pady=10, fill="x")

        frame = tk.Frame(self.main_frame, bg="#fff", bd=2, relief="ridge")
        frame.pack(pady=30, padx=40)

        tk.Button(frame, text="Laporan Penjualan", width=30, bg="#b6d7a8", command=self.lapjual).grid(row=0, column=0, pady=10)
        tk.Button(frame, text="Laporan Pembelian", width=30, bg="#a4c2f4", command=self.lapbeli).grid(row=1, column=0, pady=10)
        tk.Button(frame, text="Detail Penjualan", width=30, bg="#ffe599", command=self.lapdetailjual).grid(row=2, column=0, pady=10)
        tk.Button(frame, text="Detail Pembelian", width=30, bg="#f9cb9c", command=self.lapdetailbeli).grid(row=3, column=0, pady=10)
        tk.Button(frame, text="Inventori Stok Barang", width=30, bg="#ead1dc", command=self.inventori).grid(row=4, column=0, pady=10)

    def lapjual(self):
        self.clear_frame()
        tk.Label(
            self.main_frame, text="Laporan Penjualan",
            font=("Times New Roman", 16, "bold"), bg="#fce5cd"
        ).pack(pady=10, fill="x")

        frame = tk.Frame(self.main_frame, bg="#fff")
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
            self.main_frame,
            text="Export to CSV",
            bg="#b6d7a8",
            command=lambda: self.export_to_csv(data, kolom, "laporan_penjualan.csv")
        ).pack(pady=10)


    def lapbeli(self):
        self.clear_frame()
        tk.Label(
            self.main_frame, text="Laporan Pembelian",
            font=("Times New Roman", 16, "bold"), bg="#c9daf8"
        ).pack(pady=10, fill="x")

        frame = tk.Frame(self.main_frame, bg="#fff")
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
            self.main_frame,
            text="Export to CSV",
            bg="#b6d7a8",
            command=lambda: self.export_to_csv(data, kolom, "laporan_pembelian.csv")
        ).pack(pady=10)

    def lapdetailjual(self):
        self.clear_frame()
        tk.Label(
            self.main_frame, text="Laporan Detail Penjualan",
            font=("Times New Roman", 16, "bold"), bg="#f9cb9c"
        ).pack(pady=10, fill="x")

        frame = tk.Frame(self.main_frame, bg="#fff")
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
            self.main_frame,
            text="Export to CSV",
            bg="#b6d7a8",
            command=lambda: self.export_to_csv(data, kolom, "laporan_detail_penjualan.csv")
        ).pack(pady=10)


    def lapdetailbeli(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="Laporan Detail Pembelian", font=("Times New Roman", 16, "bold"), bg="#d9ead3").pack(pady=10, fill="x")

        frame = tk.Frame(self.main_frame, bg="#fff")
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        kolom = ("faktur", "tanggal", "kode", "jumlah", "harga_beli", "total_harga")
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
            self.main_frame,
            text="Export to CSV",
            bg="#b6d7a8",
            command=lambda: self.export_to_csv(data, kolom, "laporan_detail_pembelian.csv")
        ).pack(pady=10)

    def inventori(self):
        self.clear_frame()
        tk.Label(self.main_frame, text="Inventori Barang", font=("Times New Roman", 16, "bold"), bg="#ead1dc").pack(pady=10, fill="x")
    
        frame = tk.Frame(self.main_frame, bg="#fff")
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
            self.main_frame,
            text="Export to CSV",
            bg="#b6d7a8",
            command=lambda: self.export_to_csv(data, kolom, "inventori.csv")
        ).pack(pady=10)

    
    def export_to_csv(self, data, kolom, default_name="laporan.csv"):
        if not data:
            messagebox.showwarning("Tidak ada data", "Tidak ada data untuk diekspor.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=default_name
        )
        if not file_path:
            return

        try:
            df = pd.DataFrame(data, columns=kolom)
            df.to_csv(file_path, index=False, encoding="utf-8-sig")
            messagebox.showinfo("Berhasil", f"Data berhasil diekspor ke {file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Gagal menulis file CSV: {e}")

    def quit(self):
        self.root.quit()

if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = Aplikasi5D(root)

    root.mainloop()
