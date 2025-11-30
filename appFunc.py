import tkinter as tk
from configDB import init_db
from barangFunc import BarangFunc
from stockFunc import StockFunc
from hargaFunc import HargaFunc
from pembelianFunc import PembelianFunc
from penjualanFunc import PenjualanFunc
from laporanFunc import LaporanFunc
from exportToCsv import ExportCsv
from menuFunc import MenuFunc

# Desain GUI
class Aplikasi5D:
    def __init__(self):
        # Init database
        init_db()

        # Buat root langsung di sini
        self.root = tk.Tk()
        self.root.title("Aplikasi Inventori Barang 5D")
        self.root.geometry("1280x720")
        self.root.resizable(False, False)

        # Instance semua modul fungsi
        self.barang = BarangFunc(self)
        self.stocks = StockFunc(self)
        self.hargas = HargaFunc(self)
        self.pembelians = PembelianFunc(self)
        self.penjualans = PenjualanFunc(self)
        self.laporans = LaporanFunc(self)
        self.exports = ExportCsv(self)
        self.menu = MenuFunc(self)

        # Setup menu
        self.menu.setup_menu()

        # Frame utama
        self.main_frame = tk.Frame(self.root, bg="#fff")
        self.main_frame.pack(fill="both", expand=True)

        # Tampilan awal
        self.tampil_awal()

    def run(self):
        self.root.mainloop()

    def clear_frame(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def tampil_awal(self):
        tk.Label(
            self.main_frame,
            text="Selamat Datang di Aplikasi Inventory Kelas 5D",
            font=("Times New Roman", 24, "bold"),
            fg="#000",
        ).pack(pady=10)

        tk.Label(
            self.main_frame,
            text="NIM: 236152008",
            font=("Times New Roman", 20, "bold"),
            fg="#000",
        ).pack()

        tk.Label(
            self.main_frame,
            text="Nama: Ade Nugraha",
            font=("Times New Roman", 20, "bold"),
            fg="#000",
        ).pack()

    # Koleksi Fungsi
    def input_barang(self):
        self.barang.input_barang()

    def on_simpan(self):
        self.barang.on_simpan()

    def tampil_stock(self):
        self.stocks.tampil_stock()

    def cari_stock(self):
        self.stocks.cari_stock()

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

