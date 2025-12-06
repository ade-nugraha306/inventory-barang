import tkinter as tk
from tkinter import ttk, messagebox
from mysql.connector import Error
from configDB import koneksi

class PembelianFunc:
    DEBOUNCE_MS = 300  # ms delay for search debounce
    
    def __init__(self, app):
        self.app = app
        self.search_after_id = None
        self.map_barang = {}         # kode -> (nama, harga_beli)
        self.display_to_kode = {}    # displayed string -> kode
        self.is_selecting = False    # flag to prevent recursive events
        
        # Configure style for better cross-platform compatibility
        style = ttk.Style()
        # Use clam theme for better cross-platform consistency
        try:
            style.theme_use('clam')
        except:
            pass
        
        style.configure(
            "Editable.TCombobox",
            foreground="black",
            fieldbackground="white",
            background="white",
            selectbackground="#0078d7",
            selectforeground="white"
        )
    
    def pembelian(self):
        self.app.clear_frame()

        tk.Label(
            self.app.main_frame,
            text="Transaksi Pembelian Barang",
            font=("Arial", 18, "bold"),
            bg="#d9ead3"
        ).pack(pady=10, fill="x")

        # =============== MASTER FORM PEMBELIAN ===============
        frame_master = tk.Frame(self.app.main_frame, bg="#fff", bd=2, relief="ridge")
        frame_master.pack(padx=20, pady=10, fill="x")

        self.var_faktur_master = tk.StringVar()
        self.var_tanggal_master = tk.StringVar()
        self.var_total_master = tk.StringVar(value="0")

        tk.Label(frame_master, text="Faktur", bg="#fff").grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )
        tk.Entry(frame_master, width=20, textvariable=self.var_faktur_master).grid(
            row=0, column=1, padx=5, pady=5
        )

        tk.Label(frame_master, text="Tanggal (YYYY-MM-DD)", bg="#fff").grid(
            row=1, column=0, padx=5, pady=5, sticky="w"
        )
        tk.Entry(frame_master, width=20, textvariable=self.var_tanggal_master).grid(
            row=1, column=1, padx=5, pady=5
        )

        tk.Label(frame_master, text="Grand Total (Rp)", bg="#fff").grid(
            row=2, column=0, padx=5, pady=5, sticky="w"
        )
        tk.Entry(
            frame_master, width=20, textvariable=self.var_total_master,
            state="readonly"
        ).grid(row=2, column=1, padx=5, pady=5)

        btn_frame_master = tk.Frame(frame_master, bg="#fff")
        btn_frame_master.grid(row=3, column=0, columnspan=2, pady=10)
        
        tk.Button(
            btn_frame_master, text="Buat Faktur", width=12, bg="#a8d08d",
            command=self.aktifkan_detail
        ).pack(side="left", padx=5)

        tk.Button(
            btn_frame_master, text="Batal", width=12, bg="#f4b084",
            command=self.app.clear_frame
        ).pack(side="left", padx=5)

        # =============== DETAIL INPUT =================
        self.frame_detail = tk.Frame(
            self.app.main_frame, bg="#fff", bd=2, relief="ridge"
        )
        self.frame_detail.pack(padx=20, pady=10, fill="x")

        self.var_faktur_detail = tk.StringVar()
        self.var_kode_detail = tk.StringVar()
        self.var_display_kode = tk.StringVar()
        self.var_nama_detail = tk.StringVar()
        self.var_jumlah_detail = tk.StringVar()
        self.var_harga_detail = tk.StringVar()
        self.var_total_detail = tk.StringVar()

        # Row 0
        tk.Label(self.frame_detail, text="Faktur", bg="#fff").grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )
        self.entry_faktur_detail = tk.Entry(
            self.frame_detail, width=20,
            textvariable=self.var_faktur_detail, state="readonly"
        )
        self.entry_faktur_detail.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(self.frame_detail, text="Kode/Nama Barang", bg="#fff").grid(
            row=0, column=2, padx=5, pady=5, sticky="w"
        )
        
        # Combobox with better cross-platform support
        self.cmb_detail = ttk.Combobox(
            self.frame_detail,
            width=40,
            textvariable=self.var_display_kode,
            state="normal",
            style="Editable.TCombobox"
        )
        self.cmb_detail.grid(row=0, column=3, padx=5, pady=5, columnspan=2)
        
        # Bind events - simplified to avoid conflicts
        self.cmb_detail.bind("<<ComboboxSelected>>", self.on_pilih_barang_detail)
        self.cmb_detail.bind("<KeyRelease>", self.on_combobox_keyrelease)
        self.cmb_detail.bind("<FocusIn>", self.on_combobox_focus)
        self.cmb_detail.bind("<Button-1>", self.on_combobox_click)

        # Row 1
        tk.Label(self.frame_detail, text="Nama", bg="#fff").grid(
            row=1, column=0, padx=5, pady=5, sticky="w"
        )
        self.entry_nama_detail = tk.Entry(
            self.frame_detail, width=30,
            textvariable=self.var_nama_detail,
            state="readonly"
        )
        self.entry_nama_detail.grid(row=1, column=1, padx=5, pady=5, columnspan=2)

        tk.Label(self.frame_detail, text="Harga Beli", bg="#fff").grid(
            row=1, column=3, padx=5, pady=5, sticky="w"
        )
        ent_harga = tk.Entry(
            self.frame_detail, width=15, textvariable=self.var_harga_detail
        )
        ent_harga.grid(row=1, column=4, padx=5, pady=5)
        ent_harga.bind("<KeyRelease>", self.hitung_total_detail)

        # Row 2
        tk.Label(self.frame_detail, text="Jumlah", bg="#fff").grid(
            row=2, column=0, padx=5, pady=5, sticky="w"
        )
        ent_jumlah = tk.Entry(
            self.frame_detail, width=10, textvariable=self.var_jumlah_detail
        )
        ent_jumlah.grid(row=2, column=1, padx=5, pady=5, sticky="w")
        ent_jumlah.bind("<KeyRelease>", self.hitung_total_detail)

        tk.Label(self.frame_detail, text="Total Item", bg="#fff").grid(
            row=2, column=2, padx=5, pady=5, sticky="w"
        )
        tk.Entry(
            self.frame_detail, width=20,
            textvariable=self.var_total_detail,
            state="readonly"
        ).grid(row=2, column=3, padx=5, pady=5, sticky="w")

        tk.Button(
            self.frame_detail, text="Tambah Item", width=12, bg="#a8d08d",
            command=self.tambah_ke_preview
        ).grid(row=2, column=4, pady=10)

        # =============== TABEL PREVIEW DETAIL ===============
        frame_table = tk.Frame(self.app.main_frame, bg="#fff")
        frame_table.pack(fill="both", expand=True, padx=20, pady=10)

        # Add scrollbar
        scroll_y = tk.Scrollbar(frame_table, orient="vertical")
        scroll_y.pack(side="right", fill="y")

        kolom = ("faktur", "kode", "nama", "jumlah", "harga", "total")
        self.tree_detail = ttk.Treeview(
            frame_table, columns=kolom, show="headings",
            yscrollcommand=scroll_y.set
        )
        scroll_y.config(command=self.tree_detail.yview)
        
        for k in kolom:
            self.tree_detail.heading(k, text=k.capitalize())
            width = 150 if k == "nama" else 100
            self.tree_detail.column(k, width=width, anchor="center")
        
        self.tree_detail.pack(fill="both", expand=True)

        # Tombol bawah tabel
        btn_frame = tk.Frame(self.app.main_frame, bg="#fff")
        btn_frame.pack(fill="x", padx=20, pady=10)

        tk.Button(
            btn_frame, text="Hapus Item", width=12, bg="#f4b084",
            command=self.hapus_item_preview
        ).pack(side="left")

        tk.Button(
            btn_frame, text="Simpan Transaksi", width=15, bg="#6aa84f",
            command=self.simpan_transaksi
        ).pack(side="right")

        # Disable detail form initially
        self.disable_detail_form()

    # =====================================================
    # Event handlers untuk combobox
    # =====================================================

    def on_combobox_focus(self, event=None):
        """When combobox gets focus, load initial data if empty"""
        if not self.cmb_detail["values"]:
            self.search_barang_pembelian("")

    def on_combobox_click(self, event=None):
        """When combobox is clicked, ensure dropdown is populated"""
        if not self.cmb_detail["values"]:
            self.search_barang_pembelian("")

    def on_combobox_keyrelease(self, event=None):
        """Debounced key release handler for combobox typing"""
        # Ignore navigation keys
        if event and hasattr(event, "keysym"):
            if event.keysym in ["Up", "Down", "Left", "Right", "Return", "Tab"]:
                return
        
        # Cancel previous scheduled search
        if self.search_after_id:
            try:
                self.app.main_frame.after_cancel(self.search_after_id)
            except:
                pass
            self.search_after_id = None

        # Schedule new search
        self.search_after_id = self.app.main_frame.after(
            self.DEBOUNCE_MS, self._do_search_from_combobox
        )

    def _do_search_from_combobox(self):
        """Execute the actual search"""
        keyword = (self.var_display_kode.get() or "").strip()
        self.search_after_id = None
        self.search_barang_pembelian(keyword)

    # =====================================================
    # Search and load barang
    # =====================================================

    def search_barang_pembelian(self, keyword=""):
        """
        Query DB for kode/nama matching keyword.
        Updates combobox with results.
        """
        konek = koneksi()
        if not konek:
            messagebox.showerror("Error", "Koneksi database gagal")
            return

        try:
            cur = konek.cursor()
            # Use COALESCE instead of IFNULL for better SQL compatibility
            kw = f"%{keyword}%"
            query = """
                SELECT DISTINCT d.kode, d.nama, 
                       COALESCE(h.harga_beli, 0) as harga
                FROM databarang d
                LEFT JOIN harga h ON d.kode = h.kode
                WHERE (d.kode LIKE %s OR d.nama LIKE %s)
                  AND d.hapus = 0 
                  AND d.aktif = 1
                ORDER BY d.kode
                LIMIT 200
            """
            cur.execute(query, (kw, kw))
            rows = cur.fetchall()
            
        except Error as e:
            messagebox.showerror("DB Error", f"Error saat mencari barang: {e}")
            rows = []
        finally:
            try:
                cur.close()
            except:
                pass
            try:
                konek.close()
            except:
                pass

        # Rebuild maps and display list
        self.map_barang.clear()
        self.display_to_kode.clear()
        daftar = []

        for kode, nama, harga in rows:
            kode_s = str(kode).strip()
            nama_s = str(nama).strip() if nama else ""
            harga_f = float(harga or 0)

            display = f"{kode_s} - {nama_s}"
            daftar.append(display)
            self.map_barang[kode_s] = (nama_s, harga_f)
            self.display_to_kode[display] = kode_s

        # Update combobox values
        self.cmb_detail["values"] = daftar
        if daftar:
            try:
                self.cmb_detail.event_generate("<Down>")
            except:
                pass

    # =====================================================
    # Handle item selection
    # =====================================================

    def on_pilih_barang_detail(self, event=None):
        """When user selects from combobox list"""
        if self.is_selecting:
            return
        
        self.is_selecting = True
        try:
            display = self.var_display_kode.get() or ""
            kode = self.display_to_kode.get(display)
            
            if not kode:
                # User typed a kode directly
                typed = display.strip().split()[0]  # Get first word (kode)
                if typed in self.map_barang:
                    kode = typed

            if kode and kode in self.map_barang:
                self._set_selected_barang(kode, display)
            else:
                self._clear_barang_fields()
        finally:
            self.is_selecting = False

    def _set_selected_barang(self, kode, display=None):
        """Fill fields based on selected kode"""
        if kode not in self.map_barang:
            return
        
        nama, harga = self.map_barang[kode]
        self.var_kode_detail.set(kode)
        
        if not display:
            display = f"{kode} - {nama}"
        
        self.var_display_kode.set(display)
        self.var_nama_detail.set(nama)
        
        # Set harga if available
        if harga > 0:
            self.var_harga_detail.set(f"{harga:.2f}")
        
        # Clear and recalculate total
        if not self.var_jumlah_detail.get():
            self.var_total_detail.set("")
        else:
            self.hitung_total_detail()

    def _clear_barang_fields(self):
        """Clear all barang-related fields"""
        self.var_kode_detail.set("")
        self.var_nama_detail.set("")
        self.var_harga_detail.set("")
        self.var_total_detail.set("")

    # =====================================================
    # Calculate total
    # =====================================================

    def hitung_total_detail(self, event=None):
        """Calculate total = jumlah * harga"""
        try:
            jumlah = int(self.var_jumlah_detail.get() or 0)
            harga = float(self.var_harga_detail.get() or 0)
            total = jumlah * harga
            self.var_total_detail.set(f"{total:.2f}")
        except ValueError:
            self.var_total_detail.set("")

    # =====================================================
    # Add item to preview
    # =====================================================

    def tambah_ke_preview(self):
        """Add item to treeview preview"""
        faktur = self.var_faktur_detail.get().strip()
        kode = self.var_kode_detail.get().strip()
        nama = self.var_nama_detail.get().strip()
        jumlah_str = self.var_jumlah_detail.get().strip()
        harga_str = self.var_harga_detail.get().strip()
        total_str = self.var_total_detail.get().strip()

        if not all([faktur, kode, nama, jumlah_str, harga_str, total_str]):
            messagebox.showwarning("Peringatan", "Lengkapi semua data barang!")
            return

        try:
            jumlah = int(jumlah_str)
            harga = float(harga_str)
            total = float(total_str)
        except ValueError:
            messagebox.showwarning("Peringatan", "Jumlah/Harga tidak valid!")
            return

        if jumlah <= 0:
            messagebox.showwarning("Peringatan", "Jumlah harus lebih dari 0!")
            return

        if harga < 0:
            messagebox.showwarning("Peringatan", "Harga tidak boleh negatif!")
            return

        # Check if item already in preview
        for item in self.tree_detail.get_children():
            values = self.tree_detail.item(item, "values")
            if values[1] == kode:  # kode is at index 1
                messagebox.showwarning(
                    "Duplikat",
                    f"Barang {kode} sudah ada di daftar!"
                )
                return

        # Insert to treeview
        self.tree_detail.insert(
            "", "end",
            values=(faktur, kode, nama, jumlah, f"{harga:.2f}", f"{total:.2f}")
        )

        # Clear input fields
        self._clear_input_fields()
        self.update_grand_total()
        
        # Focus back to combobox
        self.cmb_detail.focus()

    def _clear_input_fields(self):
        """Clear all input fields after adding item"""
        self.var_display_kode.set("")
        self.var_kode_detail.set("")
        self.var_nama_detail.set("")
        self.var_jumlah_detail.set("")
        self.var_harga_detail.set("")
        self.var_total_detail.set("")

    # =====================================================
    # Remove item from preview
    # =====================================================

    def hapus_item_preview(self):
        """Remove selected item from preview"""
        selected = self.tree_detail.selection()
        if not selected:
            messagebox.showwarning("Peringatan", "Pilih item yang akan dihapus!")
            return

        for item in selected:
            self.tree_detail.delete(item)

        self.update_grand_total()

    # =====================================================
    # Calculate grand total
    # =====================================================

    def update_grand_total(self):
        """Calculate and update grand total"""
        total = 0.0
        for item in self.tree_detail.get_children():
            try:
                values = self.tree_detail.item(item, "values")
                total += float(values[5])  # total is at index 5
            except (ValueError, IndexError):
                pass
        
        self.var_total_master.set(f"{total:.2f}")

    # =====================================================
    # Enable/Disable forms
    # =====================================================

    def disable_detail_form(self):
        """Disable detail form"""
        for child in self.frame_detail.winfo_children():
            if isinstance(child, (tk.Entry, ttk.Combobox, tk.Button)):
                child.configure(state="disabled")

    def enable_detail_form(self):
        """Enable detail form"""
        for child in self.frame_detail.winfo_children():

            # Combo & tombol diaktifkan
            if isinstance(child, ttk.Combobox) or isinstance(child, tk.Button):
                child.configure(state="normal")

            # Entry diaktifkan kecuali yang harus readonly
            elif isinstance(child, tk.Entry):
                # Nama harus readonly
                if child == self.entry_nama_detail:
                    child.configure(state="readonly")
                # Faktur detail readonly
                elif child == self.entry_faktur_detail:
                    child.configure(state="readonly")
                else:
                    child.configure(state="normal")

        # Set faktur dari master
        self.var_faktur_detail.set(self.var_faktur_master.get())

        # Load initial barang + buka dropdown
        self.search_barang_pembelian("")
        self.cmb_detail.focus()
        self.cmb_detail.event_generate("<Down>")

    def aktifkan_detail(self):
        """Activate detail form after faktur is created"""
        faktur = self.var_faktur_master.get().strip()
        tanggal = self.var_tanggal_master.get().strip()

        if not faktur:
            messagebox.showwarning("Peringatan", "Masukkan nomor faktur terlebih dahulu!")
            return

        if not tanggal:
            messagebox.showwarning("Peringatan", "Masukkan tanggal terlebih dahulu!")
            return

        # Validate date format (basic check)
        if len(tanggal) != 10 or tanggal[4] != "-" or tanggal[7] != "-":
            messagebox.showwarning(
                "Peringatan",
                "Format tanggal harus YYYY-MM-DD!"
            )
            return

        self.enable_detail_form()

    # =====================================================
    # Save transaction to database
    # =====================================================

    def simpan_transaksi(self):
        """Save purchase transaction to database"""
        faktur = self.var_faktur_master.get().strip()
        tanggal = self.var_tanggal_master.get().strip()
        items = self.tree_detail.get_children()

        if not faktur or not tanggal:
            messagebox.showwarning("Peringatan", "Isi faktur dan tanggal terlebih dahulu!")
            return

        if not items:
            messagebox.showwarning("Peringatan", "Belum ada item pembelian!")
            return

        konek = koneksi()
        if not konek:
            messagebox.showerror("Error", "Koneksi database gagal")
            return

        try:
            cur = konek.cursor()
            
            # Check if faktur already exists
            cur.execute("SELECT faktur FROM pembelian WHERE faktur=%s", (faktur,))
            exists = cur.fetchone()
            
            if exists:
                messagebox.showwarning(
                    "Peringatan",
                    f"Faktur {faktur} sudah ada! Gunakan nomor faktur lain."
                )
                return
            
            # Insert header pembelian
            cur.execute("""
                INSERT INTO pembelian(faktur, tanggal, grand_total_beli)
                VALUES (%s, %s, 0)
            """, (faktur, tanggal))

            grand_total = 0.0

            # Process each item
            for item in items:
                values = self.tree_detail.item(item, "values")
                _, kode, nama, jumlah, harga, total = values
                
                jumlah = int(jumlah)
                harga = float(harga)
                total = float(total)

                # Insert detail pembelian
                cur.execute("""
                    INSERT INTO detail_beli(faktur, kode, jumlah, harga_beli, total_harga)
                    VALUES (%s, %s, %s, %s, %s)
                """, (faktur, kode, jumlah, harga, total))

                grand_total += total

                # Update stock
                cur.execute("SELECT jumlah FROM stock WHERE kode=%s", (kode,))
                stok_row = cur.fetchone()
                
                if stok_row:
                    new_stock = int(stok_row[0]) + jumlah
                    cur.execute(
                        "UPDATE stock SET jumlah=%s WHERE kode=%s",
                        (new_stock, kode)
                    )
                else:
                    cur.execute(
                        "INSERT INTO stock(kode, jumlah) VALUES (%s, %s)",
                        (kode, jumlah)
                    )

                # Update harga beli in harga table
                cur.execute("SELECT id FROM harga WHERE kode=%s", (kode,))
                harga_exists = cur.fetchone()
                
                if harga_exists:
                    cur.execute(
                        "UPDATE harga SET harga_beli=%s WHERE kode=%s",
                        (harga, kode)
                    )
                else:
                    cur.execute("""
                        INSERT INTO harga(kode, harga_beli, harga_jual) 
                        VALUES (%s, %s, 0)
                    """, (kode, harga))

            # Update grand total
            cur.execute("""
                UPDATE pembelian SET grand_total_beli=%s WHERE faktur=%s
            """, (grand_total, faktur))

            konek.commit()
            messagebox.showinfo(
                "Sukses",
                f"Transaksi pembelian {faktur} berhasil disimpan!\nTotal: Rp {grand_total:,.2f}"
            )

            # Reset form
            self.pembelian()

        except Error as e:
            try:
                konek.rollback()
            except:
                pass
            messagebox.showerror("Error Database", f"Terjadi kesalahan: {e}")
        finally:
            try:
                cur.close()
            except:
                pass
            try:
                konek.close()
            except:
                pass