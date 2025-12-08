import tkinter as tk
from tkinter import ttk, messagebox
from mysql.connector import Error
from configDB import koneksi

class PenjualanFunc:
    DEBOUNCE_MS = 300

    def __init__(self, app):
        self.app = app
        self.search_after_id = None
        self.map_jual = {}
        self.display_to_kode = {}
        self.escape_pressed = False
        self.user_typing = False

        style = ttk.Style()
        style.configure("Editable.TCombobox", foreground="black",
                        fieldbackground="white", background="white")

    # UI utama penjualan
    def penjualan(self):
        self.app.clear_frame()

        tk.Label(self.app.main_frame, text="Transaksi Penjualan Barang",
                 font=("Times New Roman", 18, "bold"), bg="#f4cccc"
        ).pack(pady=10, fill="x")

        # ------------------- Form Master -------------------
        frame_master = tk.Frame(self.app.main_frame, bg="#fff", bd=2, relief="ridge")
        frame_master.pack(padx=20, pady=10, fill="x")

        self.var_nota_master = tk.StringVar()
        self.var_tanggal_jual = tk.StringVar()
        self.var_total_jual = tk.StringVar(value="0")

        tk.Label(frame_master, text="Nota").grid(row=0, column=0, padx=5, pady=5)
        tk.Entry(frame_master, width=20, textvariable=self.var_nota_master).grid(row=0, column=1)

        tk.Label(frame_master, text="Tanggal (YYYY-MM-DD)").grid(row=1, column=0, padx=5, pady=5)
        tk.Entry(frame_master, width=20, textvariable=self.var_tanggal_jual).grid(row=1, column=1)

        tk.Label(frame_master, text="Grand Total (Rp)").grid(row=2, column=0, padx=5, pady=5)
        tk.Entry(frame_master, width=20, textvariable=self.var_total_jual,
                 state="readonly").grid(row=2, column=1)

        tk.Button(frame_master, text="Buat Nota", width=12, bg="#a8d08d", 
                  command=self.aktifkan_detail_penjualan).grid(row=3, column=1, pady=10, padx=5)

        tk.Button(frame_master, text="Batal", width=12, bg="#f4b084",
                  command=self.app.clear_frame).grid(row=3, column=2, pady=10, padx=5)

        # ------------------- Detail Input -------------------
        self.frame_detail_jual = tk.Frame(self.app.main_frame, bg="#fff", bd=2, relief="ridge")
        self.frame_detail_jual.pack(padx=20, pady=10, fill="x")

        self.var_nota_detail = tk.StringVar()
        self.var_kode_jual = tk.StringVar()
        self.var_display_kode = tk.StringVar()
        self.var_nama_jual = tk.StringVar()
        self.var_jumlah_jual = tk.StringVar()
        self.var_harga_jual = tk.StringVar()
        self.var_total_item_jual = tk.StringVar()

        tk.Label(self.frame_detail_jual, text="Nota").grid(row=0, column=0, padx=5)
        self.entry_nota_detail = tk.Entry(
            self.frame_detail_jual, width=20,
            textvariable=self.var_nota_detail, state="readonly"
        )
        self.entry_nota_detail.grid(row=0, column=1)
        
        # Fitur search input
        tk.Label(self.frame_detail_jual, text="Kode").grid(row=0, column=2, padx=5)
        self.cmb_jual = ttk.Combobox(
            self.frame_detail_jual, width=30,
            textvariable=self.var_display_kode,
            state="normal", style="Editable.TCombobox"
        )
        self.cmb_jual.grid(row=0, column=3)
        self.cmb_jual.bind("<<ComboboxSelected>>", self.on_pilih_barang_jual_event)
        self.cmb_jual.bind("<KeyRelease>", self.on_combobox_keyrelease)
        self.cmb_jual.bind("<Escape>", self.on_escape_close_dropdown)
        self.cmb_jual.bind("<FocusIn>", self.on_combobox_focus)

        tk.Label(self.frame_detail_jual, text="Nama").grid(row=0, column=4, padx=5)
        self.entry_nama_jual = tk.Entry(
            self.frame_detail_jual, width=20,
            textvariable=self.var_nama_jual, state="readonly"
        )
        self.entry_nama_jual.grid(row=0, column=5)

        tk.Label(self.frame_detail_jual, text="Jumlah").grid(row=1, column=0, padx=5)
        ent_jumlah = tk.Entry(self.frame_detail_jual, width=10, textvariable=self.var_jumlah_jual)
        ent_jumlah.grid(row=1, column=1)
        ent_jumlah.bind("<KeyRelease>", self.hitung_total_jual)

        tk.Label(self.frame_detail_jual, text="Harga Jual").grid(row=1, column=2, padx=5)
        self.entry_harga_jual = tk.Entry(
            self.frame_detail_jual, width=15,
            textvariable=self.var_harga_jual, state="readonly"
        )
        self.entry_harga_jual.grid(row=1, column=3)

        tk.Label(self.frame_detail_jual, text="Total").grid(row=1, column=4, padx=5)
        self.entry_total_item = tk.Entry(
            self.frame_detail_jual, width=20,
            textvariable=self.var_total_item_jual, state="readonly"
        )
        self.entry_total_item.grid(row=1, column=5)

        tk.Button(
            self.frame_detail_jual, text="Tambah Item",
            width=12, bg="#a8d08d", command=self.tambah_ke_preview_jual
        ).grid(row=2, column=5, pady=10, sticky="w")

        # ------------------- Tabel Preview -------------------
        frame_table = tk.Frame(self.app.main_frame, bg="#fff")
        frame_table.pack(fill="both", expand=True, padx=20, pady=10)

        kolom = ("nota", "kode", "nama", "jumlah", "harga", "total")
        self.tree_jual = ttk.Treeview(frame_table, columns=kolom, show="headings")
        for k in kolom:
            self.tree_jual.heading(k, text=k.capitalize())
            self.tree_jual.column(k, width=120, anchor="center")
        self.tree_jual.pack(fill="both", expand=True)

        # ------------------- Tombol Bawah -------------------
        btn_frame = tk.Frame(self.app.main_frame, bg="#fff")
        btn_frame.pack(fill="x", padx=20, pady=10)

        tk.Button(btn_frame, text="Hapus Item", width=12, bg="#f4b084",
                  command=self.hapus_item_preview_jual).pack(side="left")
        tk.Button(btn_frame, text="Simpan Transaksi", width=15, bg="#6aa84f",
                  command=self.simpan_transaksi_penjualan).pack(side="right")

        self.disable_detail_form_penjualan()

    # Enable/Disable input detail
    def disable_detail_form_penjualan(self):
        for child in self.frame_detail_jual.winfo_children():
            if isinstance(child, tk.Entry):
                child.configure(state="disabled")
            elif isinstance(child, tk.Button):
                child.configure(state="disabled")

    def enable_detail_form_penjualan(self):
        for child in self.frame_detail_jual.winfo_children():
            if isinstance(child, ttk.Combobox) or isinstance(child, tk.Button):
                child.configure(state="normal")
            elif isinstance(child, tk.Entry):
                if child in (self.entry_nama_jual, self.entry_nota_detail, self.entry_harga_jual, self.entry_total_item):
                    child.configure(state="readonly")
                else:
                    child.configure(state="normal")

        # Set nomor nota detail
        self.var_nota_detail.set(self.var_nota_master.get())

        # Reset state
        self.escape_pressed = False
        self.user_typing = False

        # Fokus ke combobox
        self.cmb_jual.focus()

        # Jalankan search awal
        self.search_barang_penjualan("")

        # BUKA DROPDOWN setelah UI selesai render
        self.cmb_jual.after_idle(lambda: self.cmb_jual.event_generate("<Down>"))

        self.var_nota_detail.set(self.var_nota_master.get())
        self.search_barang_penjualan("")

    def aktifkan_detail_penjualan(self):
        if not self.var_nota_master.get().strip() or not self.var_tanggal_jual.get().strip():
            messagebox.showwarning("Warning", "Isi nota & tanggal!")
            return
        self.enable_detail_form_penjualan()

    # ESC handler
    def on_escape_close_dropdown(self, event=None):
        self.escape_pressed = True
        self.user_typing = False
        self.cmb_jual.selection_clear()
        self.app.main_frame.focus_set()
        return "break"

    # Search input & autofill
    def on_combobox_focus(self, event=None):
        self.escape_pressed = False
        self.user_typing = False

    def on_combobox_keyrelease(self, event=None):
        keysym = getattr(event, "keysym", "")

        if keysym == "Return":
            if self.search_after_id:
                self.app.main_frame.after_cancel(self.search_after_id)
            self.user_typing = True
            self.escape_pressed = False
            self._do_search_from_combobox()
            return

        self.user_typing = True
        self.escape_pressed = False

        if self.search_after_id:
            self.app.main_frame.after_cancel(self.search_after_id)

        self.search_after_id = self.app.main_frame.after(
            self.DEBOUNCE_MS, self._do_search_from_combobox
        )

    def _do_search_from_combobox(self):
        self.search_after_id = None
        self.search_barang_penjualan((self.var_display_kode.get() or "").strip())

    def search_barang_penjualan(self, keyword=""):
        konek = koneksi()
        if not konek:
            return

        try:
            cur = konek.cursor()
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
        except:
            rows = []
        finally:
            try: cur.close()
            except: pass
            try: konek.close()
            except: pass

        self.map_jual.clear()
        self.display_to_kode.clear()

        daftar = []
        for kode, nama, harga, stok in rows:
            kode_s = str(kode)
            nama_s = str(nama or "")
            harga_f = float(harga or 0)
            stok_i = int(stok or 0)

            display = f"{kode_s} - {nama_s} (stok: {stok_i})"
            daftar.append(display)

            self.map_jual[kode_s] = (nama_s, harga_f, stok_i)
            self.display_to_kode[display] = kode_s

        current_text = self.var_display_kode.get()
        self.cmb_jual["values"] = daftar

        # Auto-open dropdown ketika mengetik
        if daftar and self.user_typing and not self.escape_pressed:
            self.cmb_jual.after(80, lambda: self.cmb_jual.event_generate("<Down>"))

        # Auto-select jika match 1:1
        if current_text in self.display_to_kode:
            self._set_selected_barang(self.display_to_kode[current_text], current_text)

    # Pilih barang → autofill field
    def on_pilih_barang_jual_event(self, event=None):
        display = self.var_display_kode.get() or ""
        kode = self.display_to_kode.get(display)

        if not kode and display.strip() in self.map_jual:
            kode = display.strip()

        if kode:
            self._set_selected_barang(kode, display)
        else:
            self.var_kode_jual.set("")
            self.var_nama_jual.set("")
            self.var_harga_jual.set("")
            self.var_total_item_jual.set("")

    def _set_selected_barang(self, kode, display=None):
        nama, harga, stok = self.map_jual.get(kode, ("", 0, 0))
        self.var_kode_jual.set(kode)

        if not display:
            display = f"{kode} - {nama} (stok: {stok})"

        self.var_display_kode.set(display)
        self.var_nama_jual.set(nama)
        self.var_harga_jual.set(str(harga))
        self.hitung_total_jual()
        self.user_typing = False

    # Hitung total item
    def hitung_total_jual(self, event=None):
        try:
            total = int(self.var_jumlah_jual.get()) * float(self.var_harga_jual.get())
            self.var_total_item_jual.set(str(total))
        except:
            self.var_total_item_jual.set("")

    # Tambah item ke tabel
    def tambah_ke_preview_jual(self):
        nota = self.var_nota_detail.get()
        kode = self.var_kode_jual.get()
        nama = self.var_nama_jual.get()
        jumlah = self.var_jumlah_jual.get()
        harga = self.var_harga_jual.get()
        total = self.var_total_item_jual.get()

        if not (nota and kode and jumlah and harga and total):
            messagebox.showwarning("Warning!", "Lengkapi data barang!")
            return

        try:
            jumlah_i = int(jumlah)
            harga_f = float(harga)
            total_f = float(total)
        except:
            messagebox.showwarning("Warning!", "Jumlah / Harga tidak valid!")
            return

        stok_available = self.map_jual.get(kode, (None, None, 0))[2]

        if stok_available < jumlah_i:
            messagebox.showwarning("Stok Tidak Cukup", f"Stok {kode} hanya {stok_available} unit!")
            return

        self.tree_jual.insert("", "end", values=(nota, kode, nama, jumlah_i, harga_f, total_f))

        self.var_display_kode.set("")
        self.var_kode_jual.set("")
        self.var_nama_jual.set("")
        self.var_jumlah_jual.set("")
        self.var_harga_jual.set("")
        self.var_total_item_jual.set("")
        self.cmb_jual.focus()
        self.user_typing = False

        self.search_barang_penjualan("")
        self.update_grand_total_penjualan()

    # Hapus item
    def hapus_item_preview_jual(self):
        selected = self.tree_jual.selection()
        if not selected:
            messagebox.showwarning("Warning", "Pilih item dulu!")
            return
        for item in selected:
            self.tree_jual.delete(item)
        self.update_grand_total_penjualan()

    # Total nota
    def update_grand_total_penjualan(self):
        total = 0
        for item in self.tree_jual.get_children():
            try:
                total += float(self.tree_jual.item(item, "values")[5])
            except:
                pass
        self.var_total_jual.set(str(total))

    # Simpan transaksi
    def simpan_transaksi_penjualan(self):
        nota = self.var_nota_master.get().strip()
        tanggal = self.var_tanggal_jual.get().strip()
        items = self.tree_jual.get_children()

        if not nota or not tanggal:
            messagebox.showwarning("Warning!", "Isi nota & tanggal!")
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

            cur.execute("SELECT nota FROM penjualan WHERE nota=%s", (nota,))
            if not cur.fetchone():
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

                cur.execute("SELECT jumlah FROM stock WHERE kode=%s FOR UPDATE", (kode,))
                stok = cur.fetchone()
                stok_qty = int(stok[0]) if stok else 0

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

            cur.execute("UPDATE penjualan SET grand_total_jual=%s WHERE nota=%s",
                        (grand_total, nota))

            konek.commit()
            messagebox.showinfo("Sukses", f"Transaksi penjualan {nota} berhasil disimpan")
            self.penjualan()

        except Error as e:
            konek.rollback()
            messagebox.showerror("DB Error", str(e))
        finally:
            try: cur.close()
            except: pass
            try: konek.close()
            except: pass
