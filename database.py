import sqlite3
from sqlite3 import Error

class DatabaseManager:
    def __init__(self, db_file):
        """Inisialisasi koneksi ke file database."""
        self.db_file = db_file
        self.conn = None
        self.create_connection()
        self.create_tables()
        self.ensure_default_admin()

    def create_connection(self):
        """Membuat koneksi ke database SQLite."""
        try:
            self.conn = sqlite3.connect(self.db_file, check_same_thread=False)
            # Mengaktifkan dukungan foreign key
            self.conn.execute("PRAGMA foreign_keys = ON;")
        except Error as e:
            print(f"Error saat koneksi database: {e}")

    def ensure_default_admin(self):
        """Pastikan ada akun admin default agar login bisa digunakan."""
        if self.conn is None:
            return

        count = self.fetch_data("SELECT COUNT(*) FROM admin")
        if count and count[0][0] == 0:
            self.execute_query(
                "INSERT INTO admin (username, password) VALUES (?, ?)",
                ("admin", "admin123")
            )

    def create_tables(self):
        """Membuat tabel jika belum ada."""
        query_admin = """
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        );"""

        query_employees = """
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            tipe_karyawan TEXT NOT NULL,
            gaji_pokok REAL NOT NULL
        );"""

        query_payroll = """
        CREATE TABLE IF NOT EXISTS payroll (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER,
            total_gaji REAL NOT NULL,
            gaji_pokok REAL NOT NULL DEFAULT 0,
            tunjangan REAL NOT NULL DEFAULT 0,
            potongan REAL NOT NULL DEFAULT 0,
            hari_kerja INTEGER NOT NULL DEFAULT 0,
            hari_kerja_standard INTEGER NOT NULL DEFAULT 22,
            tanggal DATE NOT NULL,
            FOREIGN KEY(employee_id) REFERENCES employees(id) ON DELETE CASCADE
        );"""

        query_attendance = """
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            tanggal TEXT NOT NULL,
            hadir INTEGER NOT NULL DEFAULT 1,
            jam_kerja REAL NOT NULL DEFAULT 8,
            catatan TEXT DEFAULT '',
            FOREIGN KEY(employee_id) REFERENCES employees(id) ON DELETE CASCADE,
            UNIQUE(employee_id, tanggal)
        );"""

        try:
            cursor = self.conn.cursor()
            cursor.execute(query_admin)
            cursor.execute(query_employees)
            cursor.execute(query_attendance)

            # Pastikan tabel payroll memiliki aturan ON DELETE CASCADE
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='payroll'")
            has_payroll = cursor.fetchone() is not None
            if has_payroll:
                cursor.execute("PRAGMA table_info(payroll)")
                columns = {row[1] for row in cursor.fetchall()}
                if 'gaji_pokok' not in columns:
                    cursor.execute("ALTER TABLE payroll ADD COLUMN gaji_pokok REAL NOT NULL DEFAULT 0")
                if 'tunjangan' not in columns:
                    cursor.execute("ALTER TABLE payroll ADD COLUMN tunjangan REAL NOT NULL DEFAULT 0")
                if 'potongan' not in columns:
                    cursor.execute("ALTER TABLE payroll ADD COLUMN potongan REAL NOT NULL DEFAULT 0")
                if 'hari_kerja' not in columns:
                    cursor.execute("ALTER TABLE payroll ADD COLUMN hari_kerja INTEGER NOT NULL DEFAULT 0")
                if 'hari_kerja_standard' not in columns:
                    cursor.execute("ALTER TABLE payroll ADD COLUMN hari_kerja_standard INTEGER NOT NULL DEFAULT 22")
            else:
                cursor.execute(query_payroll)

            self.conn.commit()
        except Error as e:
            print(f"Error saat membuat tabel: {e}")

    def execute_query(self, query, params=()):
        """Eksekusi perintah SQL untuk INSERT, UPDATE, DELETE."""
        try:
            self.conn.execute("PRAGMA foreign_keys = ON")
            cursor = self.conn.cursor()
            cursor.execute(query, params)
            self.conn.commit()
            return cursor
        except Error as e:
            print(f"Error Query: {e}")
            return None

    def fetch_data(self, query, params=()):
        """Mengambil data (SELECT) dari database."""
        try:
            self.conn.execute("PRAGMA foreign_keys = ON")
            cursor = self.conn.cursor()
            cursor.execute(query, params)
            return cursor.fetchall()
        except Error as e:
            print(f"Error Fetch: {e}")
            return []

    def close(self):
        """Menutup koneksi database."""
        if self.conn:
            self.conn.close()

# Instance database untuk diimpor oleh file lain
db = DatabaseManager("database.db")