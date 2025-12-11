import tkinter as tk
from tkinter import ttk, messagebox
from mysql.connector import Error
from configDB import koneksi

class HargaFunc:
    DEBOUNCE_MS = 300

    def __init__(self, app):
        self.app = app
        self.search_after_id = None
        self.map_barang = {}         
        self.display_to_kode = {}    
        self.escape_pressed = False
        self.user_typing = False
        self.limit = 10
        self.halaman = 1
        self.total_halaman = 1


        style = ttk.Style()
        # optional: keep cross-platform theme safety
        try:
            style.theme_use('clam')
        except:
            pass

        style.configure("Editable.TCombobox",
                        foreground="black",
                        fieldbackground="white",
                        background="white")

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
        # use editable combobox so user can type
        self.cmb_barang = ttk.Combobox(frame_harga, width=40, textvariable=self.var_kode_harga, state="normal", style="Editable.TCombobox")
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
                # === Pagination controls ===
        frame_page = tk.Frame(self.app.main_frame, bg="#fff")
        frame_page.pack(pady=10)

        tk.Button(frame_page, text="<< Prev", width=10,
                  command=self.prev_page).pack(side="left", padx=5)

        self.lbl_page = tk.Label(frame_page, text="Page 1 of 1", bg="#fff")
        self.lbl_page.pack(side="left", padx=10)

        tk.Button(frame_page, text="Next >>", width=10,
                  command=self.next_page).pack(side="left", padx=5)

        # Hitung total halaman dan tampilkan halaman 1
        self.hitung_total_halaman()
        self.tampil_data_harga_paged()


        # load data awal
        self.load_barang()

        # bind events
        self.cmb_barang.bind("<KeyRelease>", self.on_combobox_keyrelease)
        self.cmb_barang.bind("<<ComboboxSelected>>", self.on_select_barang)
        self.cmb_barang.bind("<FocusIn>", self.on_combobox_focus)
        self.cmb_barang.bind("<Escape>", self.on_escape_close_dropdown)
        self.cmb_barang.bind("<Button-1>", self.on_combobox_click)

    # -----------------------
    # Load & helper functions
    # -----------------------
    def load_barang(self):
        """Load all databarang into combobox initial values and maps (used on start)."""
        konek = koneksi()
        if not konek:
            return
        try:
            cur = konek.cursor()
            cur.execute("SELECT kode, nama FROM databarang WHERE hapus=0 AND aktif=1 ORDER BY kode")
            barang = cur.fetchall() or []
            daftar = []
            self.map_barang.clear()
            self.display_to_kode.clear()
            for kode, nama in barang:
                kode_s = str(kode).strip()
                nama_s = str(nama or "").strip()
                display = f"{kode_s} - {nama_s}"
                daftar.append(display)
                self.map_barang[kode_s] = (nama_s, 0.0)   # harga_jual unknown here
                self.display_to_kode[display] = kode_s
            self.cmb_barang["values"] = daftar
        except Error as e:
            messagebox.showerror("Error!", f"Gagal mengambil databarang: {e}")
        finally:
            try: cur.close()
            except: pass
            try: konek.close()
            except: pass

    def on_combobox_focus(self, event=None):
        """When combobox gets focus, load initial data if empty and reset flags."""
        self.escape_pressed = False
        self.user_typing = False
        if not self.cmb_barang["values"]:
            self.search_barang_harga("")

    def on_combobox_click(self, event=None):
        """When user clicks combobox, ensure data is loaded."""
        if not self.cmb_barang["values"]:
            self.search_barang_harga("")

    def on_escape_close_dropdown(self, event=None):
        """Handle ESC: prevent immediate auto-open and close selection."""
        self.escape_pressed = True
        self.user_typing = False
        try:
            self.cmb_barang.selection_clear()
        except:
            pass
        # move focus away so dropdown closes
        try:
            self.app.main_frame.focus_set()
        except:
            pass
        return "break"

    def on_combobox_keyrelease(self, event=None):
        """Debounced search trigger for typing in combobox."""
        # ignore navigation keys
        keysym = getattr(event, "keysym", "")
        if keysym in ("Up", "Down", "Left", "Right", "Return", "Tab"):
            if keysym == "Return":
                # immediate search on Enter
                if self.search_after_id:
                    try: self.app.main_frame.after_cancel(self.search_after_id)
                    except: pass
                    self.search_after_id = None
                self.user_typing = True
                self.escape_pressed = False
                self._do_search_from_combobox()
            return

        self.user_typing = True
        self.escape_pressed = False

        # cancel pending
        if self.search_after_id:
            try:
                self.app.main_frame.after_cancel(self.search_after_id)
            except:
                pass
            self.search_after_id = None

        # schedule search
        self.search_after_id = self.app.main_frame.after(self.DEBOUNCE_MS, self._do_search_from_combobox)

    def _do_search_from_combobox(self):
        self.search_after_id = None
        keyword = (self.var_kode_harga.get() or "").strip()
        self.search_barang_harga(keyword)

    def search_barang_harga(self, keyword=""):
        """Query DB and update combobox values and internal maps."""
        konek = koneksi()
        if not konek:
            return

        try:
            cur = konek.cursor()
            kw = f"%{keyword}%"
            cur.execute("""
                SELECT d.kode, d.nama, IFNULL(h.harga_jual, 0)
                FROM databarang d
                LEFT JOIN harga h ON d.kode = h.kode
                WHERE (d.kode LIKE %s OR d.nama LIKE %s)
                  AND d.hapus = 0 AND d.aktif = 1
                ORDER BY d.kode
                LIMIT 200
            """, (kw, kw))
            rows = cur.fetchall() or []
        except Error:
            rows = []
        finally:
            try: cur.close()
            except: pass
            try: konek.close()
            except: pass

        # rebuild mapping
        self.map_barang.clear()
        self.display_to_kode.clear()
        daftar = []
        for kode, nama, harga in rows:
            kode_s = str(kode).strip()
            nama_s = str(nama or "").strip()
            harga_f = float(harga or 0)
            display = f"{kode_s} - {nama_s}"
            daftar.append(display)
            self.map_barang[kode_s] = (nama_s, harga_f)
            self.display_to_kode[display] = kode_s

        # update combobox values
        self.cmb_barang["values"] = daftar

        # auto-open dropdown only if user is actively typing and didn't press ESC
        if daftar and self.user_typing and not self.escape_pressed:
            # open after idle so UI has time to render values
            try:
                self.cmb_barang.after_idle(lambda: self.cmb_barang.event_generate("<Down>"))
            except:
                pass

    # -----------------------
    # Selection & save logic
    # -----------------------
    def on_select_barang(self, event=None):
        """When user selects from combobox or picks by typing exact kode."""
        display = self.var_kode_harga.get() or ""
        kode = self.display_to_kode.get(display)
        if not kode:
            # try typed kode (first token)
            typed = display.strip().split()[0] if display.strip() else ""
            if typed in self.map_barang:
                kode = typed

        if not kode:
            # nothing matched — clear harga
            self.var_harga_jual.set("")
            return

        # set harga from map (avoid extra DB call if we have it)
        nama, harga = self.map_barang.get(kode, ("", 0.0))
        if nama:
            # update display to canonical form
            self.var_kode_harga.set(f"{kode} - {nama}")
        if harga and float(harga) > 0:
            self.var_harga_jual.set(f"{float(harga):.2f}")
        else:
            # fetch from DB as fallback
            konek = koneksi()
            if konek:
                try:
                    cur = konek.cursor()
                    cur.execute("SELECT harga_jual FROM harga WHERE kode=%s", (kode,))
                    rs = cur.fetchone()
                    self.var_harga_jual.set(str(rs[0]) if rs else "")
                except:
                    pass
                finally:
                    try: cur.close()
                    except: pass
                    try: konek.close()
                    except: pass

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
            cur.execute("SELECT id FROM harga WHERE kode=%s", (kode,))
            exists = cur.fetchone()
            if exists:
                cur.execute("UPDATE harga SET harga_jual=%s WHERE kode=%s", (harga_jual, kode))
            else:
                cur.execute("INSERT INTO harga(kode, harga_jual, harga_beli) VALUES (%s, %s, 0)", (kode, harga_jual))
            konek.commit()
            messagebox.showinfo("Success!", f"Harga jual untuk {kode} Berhasil Disimpan!")
            self.hitung_total_halaman()
            self.tampil_data_harga_paged()
        except Error as e:
            messagebox.showerror("Error!", f"Gagal menyimpan harga: {e}")
        finally:
            try: cur.close()
            except: pass
            try: konek.close()
            except: pass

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
            hasil = cur.fetchall() or []
            for item in self.tree_harga.get_children():
                self.tree_harga.delete(item)
            for row in hasil:
                self.tree_harga.insert("", "end", values=row)
        except Error as e:
            messagebox.showerror("Error!", f"Gagal load data harga: {e}")
        finally:
            try: cur.close()
            except: pass
            try: konek.close()
            except: pass

    # ============================
    # PAGINATION
    # ============================

    def hitung_total_halaman(self):
        """Hitung total halaman tanpa filter (harga)."""
        konek = koneksi()
        if not konek:
            return
        
        try:
            cur = konek.cursor()
            cur.execute("""
                SELECT COUNT(*)
                FROM databarang d
                WHERE d.hapus = 0 AND d.aktif = 1
            """)
            total_data = cur.fetchone()[0]
        finally:
            try: cur.close()
            except: pass
            try: konek.close()
            except: pass

        self.total_halaman = max(1, (total_data + self.limit - 1) // self.limit)

    def tampil_data_harga_paged(self):
        """Tampilkan data harga sesuai halaman ke-X."""
        offset = (self.halaman - 1) * self.limit
        konek = koneksi()
        if not konek:
            return
        
        try:
            cur = konek.cursor()
            cur.execute(f"""
                SELECT d.kode, d.nama, 
                       IFNULL(h.harga_beli, 0),
                       IFNULL(h.harga_jual, 0)
                FROM databarang d
                LEFT JOIN harga h ON d.kode = h.kode
                WHERE d.hapus = 0 AND d.aktif = 1
                ORDER BY d.kode
                LIMIT {self.limit} OFFSET {offset}
            """)
            hasil = cur.fetchall()
        finally:
            try: cur.close()
            except: pass
            try: konek.close()
            except: pass

        # Bersihkan tabel
        for item in self.tree_harga.get_children():
            self.tree_harga.delete(item)

        # Isi ulang tabel
        for row in hasil:
            self.tree_harga.insert("", "end", values=row)

        # Update label halaman
        self.lbl_page.config(
            text=f"Page {self.halaman} of {self.total_halaman}"
        )

    def next_page(self):
        if self.halaman < self.total_halaman:
            self.halaman += 1
            self.tampil_data_harga_paged()

    def prev_page(self):
        if self.halaman > 1:
            self.halaman -= 1
            self.tampil_data_harga_paged()
