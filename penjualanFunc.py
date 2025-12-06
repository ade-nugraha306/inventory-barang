import tkinter as tk
from tkinter import ttk, messagebox
from mysql.connector import Error
from configDB import koneksi

class PenjualanFunc:
    DEBOUNCE_MS = 300  # ms delay for search debounce
    def __init__(self, app):
        self.app = app
        self.search_after_id = None  # for debounce
        self.map_jual = {}           # kode -> (nama, harga, stok)
        self.display_to_kode = {}    # displayed string -> kode
        style = ttk.Style()
        style.configure(
            "Editable.TCombobox",
            foreground="black",
            fieldbackground="white",
            background="white"
        )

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
        self.var_kode_jual = tk.StringVar()   # will store the actual kode (not display)
        self.var_display_kode = tk.StringVar()  # what's shown/typed in combobox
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
        # Combobox is editable (state="normal") to accept typing
        self.cmb_jual = ttk.Combobox(
            self.frame_detail_jual,
            width=30,
            textvariable=self.var_display_kode,
            state="normal",
            style="Editable.TCombobox"
        )

        self.cmb_jual.grid(row=0, column=3, padx=5, pady=5)
        # events
        self.cmb_jual.bind("<<ComboboxSelected>>", self.on_pilih_barang_jual_event)
        self.cmb_jual.bind("<KeyRelease>", self.on_combobox_keyrelease)

        tk.Label(self.frame_detail_jual, text="Nama").grid(row=0, column=4, padx=5, pady=5)
        self.entry_nama_jual = tk.Entry(
            self.frame_detail_jual,
            width=20,
            textvariable=self.var_nama_jual,
            state="readonly"
        )
        self.entry_nama_jual.grid(row=0, column=5, padx=5, pady=5)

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
            # keep Entry readonly and Combobox disabled
            if isinstance(child, tk.Entry):
                child.configure(state="disabled")
            elif isinstance(child, tk.Button):
                child.configure(state="disabled")

    def enable_detail_form_penjualan(self):
        for child in self.frame_detail_jual.winfo_children():

            # Enable combobox & tombol
            if isinstance(child, ttk.Combobox) or isinstance(child, tk.Button):
                child.configure(state="normal")

            # Entry: selective readonly
            elif isinstance(child, tk.Entry):
                if child is self.entry_nama_jual:
                    child.configure(state="readonly")
                elif child is self.entry_nota_detail:
                    child.configure(state="readonly")
                elif child is self.entry_harga_jual:
                    child.configure(state="readonly")
                else:
                    child.configure(state="normal")

        # Set nota dari master
        self.var_nota_detail.set(self.var_nota_master.get())

        # load awal (tanpa keyword)
        self.search_barang_penjualan("")

        # buka dropdown otomatis
        self.cmb_jual.focus()
        self.cmb_jual.event_generate("<Down>")

    def aktifkan_detail_penjualan(self):
        if not self.var_nota_master.get().strip():
            messagebox.showwarning("Warning", "Masukkan nomor nota dulu!")
            return

        if not self.var_tanggal_jual.get().strip():
            messagebox.showwarning("Warning", "Masukkan tanggal dulu!")
            return

        self.enable_detail_form_penjualan()


    # =====================================================
    # search + load barang yang punya stok + harga
    # =====================================================

    def on_combobox_keyrelease(self, event=None):
        """
        Debounced key release handler for combobox typing.
        Will call search_barang_penjualan after DEBOUNCE_MS.
        """
        # cancel previous scheduled search
        if self.search_after_id:
            try:
                self.app.main_frame.after_cancel(self.search_after_id)
            except Exception:
                pass
            self.search_after_id = None

        # schedule new
        self.search_after_id = self.app.main_frame.after(self.DEBOUNCE_MS, self._do_search_from_combobox)

        # also if Enter pressed, perform immediate search
        if event and getattr(event, "keysym", "") == "Return":
            if self.search_after_id:
                try:
                    self.app.main_frame.after_cancel(self.search_after_id)
                except Exception:
                    pass
            self._do_search_from_combobox()

    def _do_search_from_combobox(self):
        keyword = (self.var_display_kode.get() or "").strip()
        self.search_after_id = None
        self.search_barang_penjualan(keyword)

    def search_barang_penjualan(self, keyword=""):
        """
        Query DB for kode/nama matching keyword.
        Uses parameterized LIKE on kode and nama.
        Updates:
            - self.map_jual (kode -> (nama, harga, stok))
            - self.display_to_kode (display -> kode)
            - self.cmb_jual["values"] (list of display strings)
        """
        konek = koneksi()
        if not konek:
            return

        try:
            cur = konek.cursor()
            # allow search by kode or nama - case-insensitive
            # note: using LOWER on both sides to be DB-agnostic
            kw = f"%{keyword}%"
            cur.execute("""
                SELECT DISTINCT d.kode, d.nama, IFNULL(h.harga_jual, 0), IFNULL(s.jumlah, 0)
                FROM databarang d
                LEFT JOIN harga h ON d.kode = h.kode
                JOIN stock s ON d.kode = s.kode
                WHERE (d.kode LIKE %s OR d.nama LIKE %s)
                AND d.hapus = 0 AND d.aktif = 1 AND s.jumlah > 0
                ORDER BY d.kode
                LIMIT 200
            """, (kw, kw))
            rows = cur.fetchall()
        except Error as e:
            messagebox.showerror("DB Error", f"Error saat mencari barang: {e}")
            rows = []
        finally:
            try:
                cur.close()
            except Exception:
                pass
            try:
                konek.close()
            except Exception:
                pass

        # rebuild maps and display list
        self.map_jual.clear()
        self.display_to_kode.clear()
        daftar = []

        for kode, nama, harga, stok in rows:
            # safe conversions
            kode_s = str(kode)
            nama_s = str(nama) if nama is not None else ""
            harga_f = float(harga or 0)
            stok_i = int(stok or 0)

            display = f"{kode_s} - {nama_s} (stok: {stok_i})"
            daftar.append(display)
            self.map_jual[kode_s] = (nama_s, harga_f, stok_i)
            self.display_to_kode[display] = kode_s

        # update combobox values without changing current typed text (if user typing)
        current_text = self.var_display_kode.get()
        self.cmb_jual["values"] = daftar
        if daftar:
            try:
                self.cmb_jual.event_generate("<Down>")
            except:
                pass

        # keep dropdown open suggestion - ttk doesn't have direct open method consistently cross-platform
        # but we can set popup by event if user wants.

        # If exact one match and display equals typed keyword, auto-select it
        if current_text and current_text in self.display_to_kode:
            kode_selected = self.display_to_kode[current_text]
            self._set_selected_barang(kode_selected, current_text)


    # =====================================================
    # event pilih barang
    # =====================================================

    def on_pilih_barang_jual_event(self, event=None):
        """
        When user selects from combobox list.
        The combobox 'text' is the display string; map to kode,
        then set internal kode var and fill nama/harga.
        """
        display = self.var_display_kode.get() or ""
        kode = self.display_to_kode.get(display)
        if not kode:
            # user may have typed a kode only (e.g. "A001") -> try map by kode directly
            typed = display.strip()
            if typed in self.map_jual:
                kode = typed

        if kode:
            self._set_selected_barang(kode, display)
        else:
            # no matching item -> clear nama/harga
            self.var_kode_jual.set("")
            self.var_nama_jual.set("")
            self.var_harga_jual.set("")
            self.var_total_item_jual.set("")

    def _set_selected_barang(self, kode, display=None):
        """
        Fill fields based on kode (which must exist in self.map_jual).
        """
        nama, harga, stok = self.map_jual.get(kode, ("", 0, 0))
        self.var_kode_jual.set(kode)
        # set display field to consistent display string (use provided or rebuild)
        if not display:
            display = f"{kode} - {nama} (stok: {stok})"
        self.var_display_kode.set(display)
        self.var_nama_jual.set(nama)
        # price as string (no formatting) to keep numeric conversion simple
        self.var_harga_jual.set(str(harga))
        # recalc total in case jumlah already set
        self.hitung_total_jual()


    # =====================================================
    # hitung total per item
    # =====================================================

    def hitung_total_jual(self, event=None):
        try:
            j = int(self.var_jumlah_jual.get())
            h = float(self.var_harga_jual.get())
            self.var_total_item_jual.set(str(j * h))
        except Exception:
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

        try:
            jumlah_i = int(jumlah)
            harga_f = float(harga)
            total_f = float(total)
        except Exception:
            messagebox.showwarning("Warning!", "Jumlah / Harga tidak valid!")
            return

        # validasi stok available sebelum masuk preview (ambil stok dari map_jual jika tersedia, else cek DB)
        stok_available = None
        map_entry = self.map_jual.get(kode)
        if map_entry:
            stok_available = map_entry[2]

        if stok_available is None:
            # fallback ke DB
            konek = koneksi()
            if not konek:
                messagebox.showerror("DB Error", "Koneksi database gagal saat validasi stok.")
                return
            try:
                cur = konek.cursor()
                cur.execute("SELECT jumlah FROM stock WHERE kode=%s", (kode,))
                row = cur.fetchone()
                stok_available = int(row[0]) if row and row[0] is not None else 0
            except Error as e:
                messagebox.showerror("DB Error", f"Error saat cek stok: {e}")
                return
            finally:
                try:
                    cur.close()
                except Exception:
                    pass
                try:
                    konek.close()
                except Exception:
                    pass

        if stok_available < jumlah_i:
            messagebox.showwarning("Stok Tidak Cukup", f"Stok {kode} hanya {stok_available} unit!")
            return

        # insert to treeview
        self.tree_jual.insert("", "end", values=(nota, kode, nama, jumlah_i, harga_f, total_f))

        # reset input fields
        self.var_display_kode.set("")
        self.var_kode_jual.set("")
        self.var_nama_jual.set("")
        self.var_jumlah_jual.set("")
        self.var_harga_jual.set("")
        self.var_total_item_jual.set("")
        self.cmb_jual.focus()

        # optionally refresh search list to keep stok up-to-date (not required)
        self.search_barang_penjualan(self.var_display_kode.get())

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
            try:
                total += float(self.tree_jual.item(item, "values")[5])
            except Exception:
                pass
        self.var_total_jual.set(str(total))

    # =====================================================
    # SIMPAN TRANSAKSI KE DATABASE ✅
    # =====================================================

    def simpan_transaksi_penjualan(self):
        nota = self.var_nota_master.get().strip()
        tanggal = self.var_tanggal_jual.get().strip()
        items = self.tree_jual.get_children()

        if not nota or not tanggal:
            messagebox.showwarning("Warning!", "Isi nota & tanggal dulu!")
            return

        if not items:
            messagebox.showwarning("Warning!", "Belum ada item penjualan!")
            return

        konek = koneksi()
        if not konek:
            messagebox.showerror("DB Error", "Koneksi database gagal.")
            return

        try:
            cur = konek.cursor()
            # create penjualan jika belum ada
            cur.execute("SELECT nota FROM penjualan WHERE nota=%s", (nota,))
            exists = cur.fetchone()
            if not exists:
                cur.execute("""
                    INSERT INTO penjualan(nota, tanggal, grand_total_jual)
                    VALUES (%s, %s, 0)
                """, (nota, tanggal))

            grand_total = 0.0

            for item in items:
                note, kode, nama, jumlah, harga, total = self.tree_jual.item(item, "values")
                jumlah = int(jumlah)
                harga = float(harga)
                total = float(total)

                # cek stok up-to-date
                cur.execute("SELECT jumlah FROM stock WHERE kode=%s FOR UPDATE", (kode,))
                stok = cur.fetchone()
                stok_qty = int(stok[0]) if stok and stok[0] is not None else 0
                if stok_qty < jumlah:
                    messagebox.showwarning("Stok Kurang", f"Stok {kode} hanya {stok_qty} unit!")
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

            # reset form: reload penjualan screen
            self.penjualan()

        except Error as e:
            try:
                konek.rollback()
            except Exception:
                pass
            messagebox.showerror("DB Error", str(e))
        finally:
            try:
                cur.close()
            except Exception:
                pass
            try:
                konek.close()
            except Exception:
                pass