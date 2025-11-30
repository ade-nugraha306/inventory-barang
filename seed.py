import mysql.connector
from mysql.connector import Error
from faker import Faker
from faker_commerce import Provider as CommerceProvider

fake = Faker()
fake.add_provider(CommerceProvider)

# ===================
# KONFIG DATABASE
# ===================
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "dbsUAS5D"
}

# ===================
# FUNGSI KONEKSI (AUTO CREATE DB)
# ===================
def koneksi(create_db_missing=True):
    try:
        # 1️⃣ Koneksi ke MySQL server tanpa DB
        konek = mysql.connector.connect(
            host=db_config["host"],
            user=db_config["user"],
            password=db_config["password"],
        )

        # Jika konek dan DB belum ada → buat otomatis
        if konek.is_connected():
            cur = konek.cursor()
            if create_db_missing:
                cur.execute(f"CREATE DATABASE IF NOT EXISTS {db_config['database']}")
            cur.close()
            konek.close()

        # 2️⃣ Koneksi ke database utama
        konek = mysql.connector.connect(**db_config)
        return konek

    except Error as e:
        print(f"❌ Koneksi ke server MySQL gagal: {e}")
        return None

# ===================
# INIT DATABASE
# ===================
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
        print("✔ Semua tabel berhasil dibuat!")

    except Error as e:
        print(f"❌ Error saat membuat tabel: {e}")

    finally:
        cur.close()
        konek.close()

# ===================
# SEED DATA BARANG
# ===================
def seed_databarang(jumlah):
    konek = koneksi()
    if not konek:
        return

    try:
        cur = konek.cursor()
        satuan_list = ["pcs", "box", "unit", "pack", "liter"]

        sql = """
        INSERT INTO databarang (kode, nama, satuan, aktif, hapus)
        VALUES (%s, %s, %s, %s, %s)
        """

        for i in range(jumlah):
            kode = f"{i+1}A"
            nama = fake.ecommerce_name()
            satuan = fake.random_element(satuan_list)

            cur.execute(sql, (kode, nama, satuan, 1, 0))

        konek.commit()
        print(f"🌱 Seeded {jumlah} data barang!")

    except Error as e:
        print(f"❌ Error saat seeding: {e}")

    finally:
        cur.close()
        konek.close()

# ===================
# MAIN
# ===================
if __name__ == "__main__":
    init_db()
    seed_databarang(1000)
