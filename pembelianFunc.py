import tkinter as tk
from tkinter import ttk, messagebox
from mysql.connector import Error
from configDB import koneksi

class PembelianFunc:
    def __init__(self, app):
        self.app = app
    
    def pembelian(self):
        self.app.clear_frame()

        tk.Label(
            self.app.main_frame,
            text="Transaksi Pembelian Barang",
            font=("Times New Roman", 18, "bold"),
            bg="#d9ead3"
        ).pack(pady=10, fill="x")

        # =============== MASTER FORM PEMBELIAN ===============
        frame_master = tk.Frame(self.app.main_frame, bg="#fff", bd=2, relief="ridge")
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
            command=self.app.clear_frame
        ).grid(row=3, column=1, padx=120, pady=10, sticky="w")

        # =============== DETAIL INPUT =================
        self.frame_detail = tk.Frame(self.app.main_frame, bg="#fff", bd=2, relief="ridge")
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
        frame_table = tk.Frame(self.app.main_frame, bg="#fff")
        frame_table.pack(fill="both", expand=True, padx=20, pady=10)

        kolom = ("faktur", "kode", "nama", "jumlah", "harga", "total")
        self.tree_detail = ttk.Treeview(frame_table, columns=kolom, show="headings")
        for k in kolom:
            self.tree_detail.heading(k, text=k.capitalize())
            self.tree_detail.column(k, width=120, anchor="center")
        self.tree_detail.pack(fill="both", expand=True)

        # Tombol bawah tabel
        btn_frame_bawah = tk.Frame(self.app.main_frame, bg="#fff")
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
        except Exception as e:
            print(e)

    def hitung_total_detail(self, event=None):
        try:
            jml = int(self.var_jumlah_detail.get())
            harga = float(self.var_harga_detail.get())
            self.var_total_detail.set(str(jml * harga))
        except:
            self.var_total_detail.set("")