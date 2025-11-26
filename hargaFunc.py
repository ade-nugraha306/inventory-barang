import tkinter as tk
from tkinter import ttk, messagebox
from mysql.connector import Error
from configDB import koneksi

class HargaFunc:
    def __init__(self, app):
        self.app = app

    def harga_barang(self):
        self.app.clear_frame()
        tk.Label(
            self.app.main_frame,
            text="Form Set Harga Jual",
            font=("Times New Roman", 16, "bold"),
            bg="#ffd966"
        ).pack(pady=10, fill="x")

        frame_harga = tk.Frame(self.app.main_frame, bg="#fff", bd=2, relief="ridge")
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
        tk.Button(frame_harga, text="Batal", bg="#f4b084", width=10, command=self.app.clear_frame).grid(row=2, column=1, padx=80, pady=10, sticky="w")

        # Table Harga
        frame_table = tk.Frame(self.app.main_frame, bg="#fff")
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