import tkinter as tk
from tkinter import ttk, messagebox
from mysql.connector import Error
from configDB import koneksi

class PenjualanFunc:
    def __init__(self, app):
        self.app = app

    def penjualan(self):
        self.app.clear_frame()

        tk.Label(
            self.app.main_frame,
            text="Transaksi Penjualan Barang",
            font=("Times New Roman", 18, "bold"),
            bg="#f4cccc"
        ).pack(pady=10, fill="x")

        # =============== MASTER FORM PENJUALAN ===============
        frame_master = tk.Frame(self.app.main_frame, bg="#fff", bd=2, relief="ridge")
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
            command=self.app.clear_frame
        ).grid(row=3, column=1, padx=120, pady=10, sticky="w")


        # =============== DETAIL INPUT =================
        self.frame_detail_jual = tk.Frame(self.app.main_frame, bg="#fff", bd=2, relief="ridge")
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
        self.entry_harga_jual = tk.Entry(
            self.frame_detail_jual,
            width=15,
            textvariable=self.var_harga_jual,
            state="readonly"
        )
        self.entry_harga_jual.grid(row=1, column=3, padx=5, pady=5)


        tk.Label(self.frame_detail_jual, text="Total").grid(row=1, column=4, padx=5, pady=5)
        tk.Entry(self.frame_detail_jual, width=20,
                textvariable=self.var_total_item_jual,
                state="readonly").grid(row=1, column=5, padx=5, pady=5)

        tk.Button(
            self.frame_detail_jual, text="Tambah Item", width=12, bg="#a8d08d",
            command=self.tambah_ke_preview_jual
        ).grid(row=2, column=5, pady=10, sticky="w")

        # =============== TABEL PREVIEW DETAIL ===============
        frame_table = tk.Frame(self.app.main_frame, bg="#fff")
        frame_table.pack(fill="both", expand=True, padx=20, pady=10)

        kolom = ("nota", "kode", "nama", "jumlah", "harga", "total")
        self.tree_jual = ttk.Treeview(frame_table, columns=kolom, show="headings")
        for k in kolom:
            self.tree_jual.heading(k, text=k.capitalize())
            self.tree_jual.column(k, width=120, anchor="center")
        self.tree_jual.pack(fill="both", expand=True)

        # Tombol bawah tabel
        btn_frame = tk.Frame(self.app.main_frame, bg="#fff")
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
        self.entry_harga_jual.configure(state="readonly")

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