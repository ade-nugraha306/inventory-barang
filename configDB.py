import mysql.connector
from mysql.connector import Error
from tkinter import messagebox

db_config = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "dbsUAS5D",
}

def koneksi(create_db_missing=True):
    try:
        # konek ke server dulu (tanpa nama DB)
        konek = mysql.connector.connect(
            host=db_config["host"],
            user=db_config["user"],
            password=db_config["password"],
        )

        if konek.is_connected():
            cur = konek.cursor()
            if create_db_missing:
                cur.execute(f"CREATE DATABASE IF NOT EXISTS {db_config['database']}")
                cur.close()
                konek.close()

        # koneksi ke database utama
        konek = mysql.connector.connect(**db_config)
        return konek

    except Error as e:
        messagebox.showerror(
            "Koneksi ke server MySQL gagal", f"Terjadi Koneksi Error {e}"
        )

def init_db():
    konek = koneksi()
    if not konek:
        return
    try:
        cur = konek.cursor()
        
        # Tabel Databarang
        cur.execute("""
            CREATE TABLE IF NOT EXISTS databarang (
                id INT AUTO_INCREMENT PRIMARY KEY,
                kode VARCHAR(15) UNIQUE,
                nama VARCHAR(50),
                satuan VARCHAR(10),
                aktif BOOLEAN,
                hapus BOOLEAN
            )
        """)

        # Tabel Stock
        cur.execute("""
            CREATE TABLE IF NOT EXISTS stock (
                id INT AUTO_INCREMENT PRIMARY KEY,
                kode VARCHAR(15) UNIQUE,
                jumlah INT DEFAULT 0,
                FOREIGN KEY (kode) REFERENCES databarang (kode) ON DELETE CASCADE
            )
        """)

        # Tabel Harga
        cur.execute("""
            CREATE TABLE IF NOT EXISTS harga(
                id INT AUTO_INCREMENT PRIMARY KEY,
                kode VARCHAR(15) UNIQUE,
                harga_jual DECIMAL(12, 2),
                harga_beli DECIMAL(12, 2),
                FOREIGN KEY (kode) REFERENCES databarang (kode) ON DELETE CASCADE
            )
        """)

        # Tabel Pembelian
        cur.execute("""
            CREATE TABLE IF NOT EXISTS pembelian(
                id INT AUTO_INCREMENT PRIMARY KEY,
                faktur VARCHAR(20) UNIQUE,
                tanggal DATE, 
                grand_total_beli DECIMAL(12, 2) DEFAULT 0
            )
        """)

        # Tabel Penjualan
        cur.execute("""
            CREATE TABLE IF NOT EXISTS penjualan(
                id INT AUTO_INCREMENT PRIMARY KEY,
                nota VARCHAR(20) UNIQUE,
                tanggal DATE, 
                grand_total_jual DECIMAL(12, 2) DEFAULT 0
            )
        """)

        # Detail Pembelian
        cur.execute("""
            CREATE TABLE IF NOT EXISTS detail_beli(
                id INT AUTO_INCREMENT PRIMARY KEY,
                faktur VARCHAR(20),
                kode VARCHAR(15),
                jumlah INT,
                harga_beli DECIMAL(12, 2),
                total_harga DECIMAL(12, 2),
                FOREIGN KEY (faktur) REFERENCES pembelian(faktur) ON DELETE CASCADE,
                FOREIGN KEY (kode) REFERENCES databarang(kode)
            )
        """)

        # Detail Penjualan
        cur.execute("""
            CREATE TABLE IF NOT EXISTS detail_jual(
                id INT AUTO_INCREMENT PRIMARY KEY,
                nota VARCHAR(20),
                kode VARCHAR(15),
                jumlah INT,
                harga_jual DECIMAL(12, 2),
                total_harga DECIMAL(12, 2),
                FOREIGN KEY (nota) REFERENCES penjualan(nota) ON DELETE CASCADE,
                FOREIGN KEY (kode) REFERENCES databarang(kode)
            )
        """)

        konek.commit()

    except Error as e:
        messagebox.showerror("Koneksi ke tabel gagal", f"DatabaseError: {e}")
    finally:
        cur.close()
        konek.close()

def simpandata(data):
    """
    data = (kode, nama, satuan)
    """
    konek = koneksi()
    if not konek:
        return False

    try:
        cur = konek.cursor()
        sql = """INSERT INTO databarang (kode, nama, satuan, aktif, hapus) 
                 VALUES (%s, %s, %s, 1, 0)"""
        cur.execute(sql, data)

        sql_stock = """INSERT INTO stock (kode, jumlah) VALUES (%s, 0)"""
        cur.execute(sql_stock, (data[0],))
        
        konek.commit()
        return True

    except Error as e:
        messagebox.showerror(
            "Terjadi kesalahan saat menyimpan data", f"Database Error: {e}"
        )
        return False
    finally:
        if konek:
            konek.close()
