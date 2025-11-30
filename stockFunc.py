import tkinter as tk
from tkinter import ttk, messagebox
from mysql.connector import Error
from configDB import koneksi

class StockFunc:
    def __init__(self, app):
        self.app = app

        # Pagination
        self.limit = 10
        self.halaman = 1
        self.total_halaman = 1

    def hitung_total_halaman(self):
        konek = koneksi()
        cur = konek.cursor()
        cur.execute("""
            SELECT COUNT(*)
            FROM databarang d
            LEFT JOIN stock s ON d.kode = s.kode
            WHERE d.hapus = 0 AND d.aktif = 1
        """)
        total_data = cur.fetchone()[0]
        cur.close()
        konek.close()

        self.total_halaman = max(1, (total_data + self.limit - 1) // self.limit)

    def hitung_total_halaman_filter(self, keyword, satuan, operator, jumlah):
        konek = koneksi()
        cur = konek.cursor()

        sql = """
            SELECT COUNT(*)
            FROM databarang d
            LEFT JOIN stock s ON d.kode = s.kode
            WHERE d.hapus = 0 AND d.aktif = 1
        """
        params = []

        if keyword:
            sql += " AND (d.kode LIKE %s OR d.nama LIKE %s)"
            params.extend([f"%{keyword}%", f"%{keyword}%"])

        if satuan:
            sql += " AND d.satuan = %s"
            params.append(satuan)

        if jumlah and operator:
            sql += f" AND s.jumlah {operator} %s"
            params.append(jumlah)

        cur.execute(sql, params)
        total_data = cur.fetchone()[0]
        cur.close()
        konek.close()

        self.total_halaman = max(1, (total_data + self.limit - 1) // self.limit)

    def tampil_stock(self):
        self.hitung_total_halaman()
        offset = (self.halaman - 1) * self.limit

        konek = koneksi()
        if not konek:
            return
        
        try:
            cur = konek.cursor()
            sql = f"""
                SELECT d.kode, d.nama, d.satuan, IFNULL(s.jumlah, 0)
                FROM databarang d
                LEFT JOIN stock s ON d.kode = s.kode
                WHERE d.hapus = 0 AND d.aktif = 1
                LIMIT {self.limit} OFFSET {offset}
            """
            cur.execute(sql)
            hasil = cur.fetchall()

            self.tree_stock.delete(*self.tree_stock.get_children())
            for row in hasil:
                self.tree_stock.insert("", "end", values=row)

            self.lbl_page.config(text=f"Page {self.halaman} of {self.total_halaman}")

        except Error as e:
            messagebox.showerror("Gagal menampilkan stok", f"DB Error: {e}")

        finally:
            cur.close()
            konek.close()

    def cari_stock(self):
        keyword = self.entry_cari.get().strip()
        satuan = self.cmb_satuan.get().strip()
        operator = self.cmb_operator.get().strip()
        jumlah = self.entry_jumlah.get().strip()

        # jika user klik cari, kembali ke halaman 1
        self.halaman = 1

        # Hitung total halaman filter
        self.hitung_total_halaman_filter(keyword, satuan, operator, jumlah)
        offset = (self.halaman - 1) * self.limit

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
            params = []

            if keyword:
                sql += " AND (d.kode LIKE %s OR d.nama LIKE %s)"
                params.extend([f"%{keyword}%", f"%{keyword}%"])

            if satuan:
                sql += " AND d.satuan = %s"
                params.append(satuan)

            if jumlah and operator:
                sql += f" AND s.jumlah {operator} %s"
                params.append(jumlah)

            sql += f" LIMIT {self.limit} OFFSET {offset}"

            cur.execute(sql, params)
            hasil = cur.fetchall()

            self.tree_stock.delete(*self.tree_stock.get_children())
            for row in hasil:
                self.tree_stock.insert("", "end", values=row)

            self.lbl_page.config(text=f"Page {self.halaman} of {self.total_halaman}")

        except Error as e:
            messagebox.showerror("Error Filter", f"Database Error: {e}")

        finally:
            cur.close()
            konek.close()

    def next_page(self):
        if self.halaman < self.total_halaman:
            self.halaman += 1

            # cek apakah ada filter aktif
            if self._filter_aktif():
                self.cari_stock()
            else:
                self.tampil_stock()

    def prev_page(self):
        if self.halaman > 1:
            self.halaman -= 1

            if self._filter_aktif():
                self.cari_stock()
            else:
                self.tampil_stock()

    def _filter_aktif(self):
        return (
            self.entry_cari.get().strip() or
            self.cmb_satuan.get().strip() or
            self.entry_jumlah.get().strip()
        )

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

        tk.Button(frame_cari, text="Cari", bg="orange", command=self.cari_stock)\
            .pack(side="left", padx=5)

        tk.Button(frame_cari, text="Reset", bg="lightgreen", command=self.tampil_stock)\
            .pack(side="left", padx=5)

        # ================= FILTER TAMBAHAN =================
        frame_filter = tk.Frame(self.app.main_frame, bg="#aaffcc")
        frame_filter.pack(pady=5)

        tk.Label(frame_filter, text="Satuan:", bg="#aaffcc").pack(side="left", padx=5)
        self.cmb_satuan = ttk.Combobox(frame_filter, width=10, values=["PCS", "PACK", "BOX", "UNIT", "LITER"])
        self.cmb_satuan.pack(side="left", padx=5)

        tk.Label(frame_filter, text="Jumlah:", bg="#aaffcc").pack(side="left", padx=5)
        self.cmb_operator = ttk.Combobox(frame_filter, width=3, values=["=", "<", ">", "<=", ">="])
        self.cmb_operator.pack(side="left", padx=2)

        self.entry_jumlah = tk.Entry(frame_filter, width=10)
        self.entry_jumlah.pack(side="left", padx=5)

        tk.Button(frame_filter, text="Filter", bg="#ffcc00", command=self.cari_stock)\
            .pack(side="left", padx=5)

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

        # ======== PAGINATION BUTTON ========
        frame_page = tk.Frame(self.app.main_frame, bg="#fff")
        frame_page.pack(pady=10)

        tk.Button(frame_page, text="<< Prev", width=10, command=self.prev_page)\
            .pack(side="left", padx=5)

        self.lbl_page = tk.Label(frame_page, text="Page 1 of 1", bg="#fff")
        self.lbl_page.pack(side="left", padx=10)

        tk.Button(frame_page, text="Next >>", width=10, command=self.next_page)\
            .pack(side="left", padx=5)

        # Muat halaman 1
        self.tampil_stock()
