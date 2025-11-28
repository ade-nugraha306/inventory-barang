import tkinter as tk

class MenuFunc:
    def __init__(self, app):
        self.app = app

    def setup_menu(self):
        menubar = tk.Menu(self.app.root)

        menu_databarang = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Data Barang", menu=menu_databarang)
        menu_databarang.add_command(label="Input Data Barang", command=self.app.input_barang)

        menu_stock = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Stock Barang", menu=menu_stock)
        menu_stock.add_command(label="Cek Stock Barang", command=self.app.stock)

        menu_harga = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Harga Barang", menu=menu_harga)
        menu_harga.add_command(label="Set Harga Jual", command=self.app.harga_barang)

        menu_pembelian = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Pembelian", menu=menu_pembelian)
        menu_pembelian.add_command(label="Transaksi Pembelian Barang", command=self.app.pembelian)

        menu_penjualan = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Penjualan", menu=menu_penjualan)
        menu_penjualan.add_command(label="Transaksi Penjualan Barang", command=self.app.penjualan)

        menu_laporan = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Laporan", menu=menu_laporan)
        menu_laporan.add_command(label="Laporan", command=self.app.laporan)
        menu_laporan.add_command(label="Pembelian", command=self.app.lapbeli)
        menu_laporan.add_command(label="Penjualan", command=self.app.lapjual)
        menu_laporan.add_command(label="Detail Beli", command=self.app.lapdetailbeli)
        menu_laporan.add_command(label="Detail Jual", command=self.app.lapdetailjual)
        menu_laporan.add_command(label="Inventory", command=self.app.inventori)

        menu_exit = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Exit", menu=menu_exit)
        menu_exit.add_command(label="Exit", command=self.app.root.quit)

        self.app.root.config(menu=menubar)
