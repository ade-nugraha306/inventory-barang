import pandas as pd
from tkinter import messagebox, filedialog

class ExportCsv:
    def __init__(self, app):
        self.app = app

    def export_to_csv(self, data, kolom, default_name="laporan.csv"):
        if not data:
            messagebox.showwarning("Tidak ada data", "Tidak ada data untuk diekspor.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=default_name
        )
        if not file_path:
            return

        try:
            df = pd.DataFrame(data, columns=kolom)
            df.to_csv(file_path, index=False, encoding="utf-8-sig")
            messagebox.showinfo("Berhasil", f"Data berhasil diekspor ke {file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Gagal menulis file CSV: {e}")
