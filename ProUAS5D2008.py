import tkinter as tk
from tkinter import ttk, messagebox
from configDB import koneksi, init_db
from barangFunc import BarangFunc
from stockFunc import StockFunc
from hargaFunc import HargaFunc
from pembelianFunc import PembelianFunc
from penjualanFunc import PenjualanFunc
from laporanFunc import LaporanFunc
from exportToCsv import exportCsv

# Desain GUI
class Aplikasi5D:
    def __init__(self, root):
        self.root = root
        self.root.title("Aplikasi Inventori Barang 5D")
        self.root.geometry("1280x720")
        self.root.resizable(False, False)
        self.barang = BarangFunc(self)
        self.stocks = StockFunc(self)
        self.hargas = HargaFunc(self)
        self.pembelians = PembelianFunc(self)
        self.penjualans = PenjualanFunc(self)
        self.laporans = LaporanFunc(self)
        self.exports = exportCsv(self)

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
        self.barang.input_barang()

    def on_simpan(self):
        self.barang.on_simpan()

    def tampil_stock(self):
        self.stocks.tampil_stock()

    def stock(self):
        self.stocks.stock()

    def harga_barang(self):
        self.hargas.harga_barang()
    
    def load_barang(self):
        self.hargas.load_barang()

    def on_pilih_barang(self, event=None):
        self.hargas.on_pilih_barang()

    def simpan_harga(self):
        self.hargas.simpan_harga()

    def load_data_harga(self):
        self.hargas.load_data_harga()

    def pembelian(self):
        self.pembelians.pembelian()

    def aktifkan_detail(self):
        self.pembelians.aktifkan_detail()

    def simpan_transaksi(self):
        self.pembelians.simpan_transaksi()

    def disable_detail_form(self):
        self.pembelians.disable_detail_form()

    def enable_detail_form(self):
        self.pembelians.enable_detail_form()

    def tambah_ke_preview(self):
        self.pembelians.tambah_ke_preview()

    def update_grand_total(self):
        self.pembelians.update_grand_total()

    def hapus_item_preview(self):
        self.pembelians.hapus_item_preview()

    def load_barang_detail(self):
        self.pembelians.load_barang_detail()

    def on_pilih_barang_detail(self, event=None):
        self.pembelians.on_pilih_barang_detail()

    def hitung_total_detail(self, event=None):
        self.pembelians.hitung_total_detail()

    def penjualan(self):
        self.penjualans.penjualan()

    def disable_detail_form_penjualan(self):
        self.penjualans.disable_detail_form_penjualan()

    def enable_detail_form_penjualan(self):
        self.penjualans.enable_detail_form_penjualan()

    def aktifkan_detail_penjualan(self):
        self.penjualans.aktifkan_detail_penjualan()

    def load_barang_penjualan(self):
        self.penjualans.load_barang_penjualan()

    def on_pilih_barang_jual(self, event=None):
        self.penjualans.on_pilih_barang_jual()

    def hitung_total_jual(self, event=None):
        self.penjualans.hitung_total_jual()

    def tambah_ke_preview_jual(self):
        self.penjualans.tambah_ke_preview_jual()

    def hapus_item_preview_jual(self):
        self.penjualans.hapus_item_preview_jual()

    def update_grand_total_penjualan(self):
        self.penjualans.update_grand_total_penjualan()

    def simpan_transaksi_penjualan(self):
        self.penjualans.simpan_transaksi_penjualan()

    def laporan(self):
        self.laporans.laporan()

    def lapjual(self):
        self.laporans.lapjual()

    def lapbeli(self):
        self.laporans.lapbeli()

    def lapdetailjual(self):
        self.laporans.lapdetailjual()

    def lapdetailbeli(self):
        self.laporans.lapdetailbeli()

    def inventori(self):
        self.laporans.inventori()

    def export_to_csv(self, data, kolom, default_name="laporan.csv"):
        self.exports.export_to_csv(data, kolom, default_name)

    def quit(self):
        self.root.quit()

if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = Aplikasi5D(root)

    root.mainloop()
