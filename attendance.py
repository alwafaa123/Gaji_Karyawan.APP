from datetime import date

from database import db


class AttendanceManager:
    @staticmethod
    def record_attendance(employee_id, tanggal=None, hadir=True, jam_kerja=8.0, catatan=""):
        """Catat kehadiran atau absen untuk karyawan."""
        try:
            employee_id = int(employee_id)
            jam_kerja = float(jam_kerja)
        except (TypeError, ValueError):
            return False, "ID karyawan atau jam kerja tidak valid."

        if tanggal is None:
            tanggal = date.today().isoformat()

        query = """
            INSERT INTO attendance (employee_id, tanggal, hadir, jam_kerja, catatan)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(employee_id, tanggal) DO UPDATE SET
                hadir=excluded.hadir,
                jam_kerja=excluded.jam_kerja,
                catatan=excluded.catatan
        """

        # SQLite on conflict requires the unique index; we will create it in DB schema.
        cursor = db.execute_query(
            query,
            (employee_id, tanggal, 1 if hadir else 0, jam_kerja, catatan.strip()),
        )
        return (cursor is not None), "Catatan absensi disimpan." if cursor is not None else "Gagal menyimpan absensi."

    @staticmethod
    def list_attendance(employee_id=None, tanggal=None):
        """Mengambil daftar absensi."""
        if employee_id is not None:
            try:
                employee_id = int(employee_id)
            except (TypeError, ValueError):
                return []

        if employee_id is not None and tanggal is not None:
            query = """
                SELECT a.id, e.nama, a.tanggal, a.hadir, a.jam_kerja, a.catatan
                FROM attendance a
                JOIN employees e ON e.id = a.employee_id
                WHERE a.employee_id = ? AND a.tanggal = ?
                ORDER BY a.tanggal DESC
            """
            return db.fetch_data(query, (employee_id, tanggal))

        if employee_id is not None:
            query = """
                SELECT a.id, e.nama, a.tanggal, a.hadir, a.jam_kerja, a.catatan
                FROM attendance a
                JOIN employees e ON e.id = a.employee_id
                WHERE a.employee_id = ?
                ORDER BY a.tanggal DESC
            """
            return db.fetch_data(query, (employee_id,))

        query = """
            SELECT a.id, e.nama, a.tanggal, a.hadir, a.jam_kerja, a.catatan
            FROM attendance a
            JOIN employees e ON e.id = a.employee_id
            ORDER BY a.tanggal DESC, e.nama ASC
        """
        return db.fetch_data(query)

    @staticmethod
    def count_present_days(employee_id, bulan=None):
        """Menghitung jumlah hari hadir pada bulan tertentu."""
        try:
            employee_id = int(employee_id)
        except (TypeError, ValueError):
            return 0

        if bulan is None:
            query = """
                SELECT COUNT(*) FROM attendance
                WHERE employee_id = ? AND hadir = 1
            """
            result = db.fetch_data(query, (employee_id,))
        else:
            query = """
                SELECT COUNT(*) FROM attendance
                WHERE employee_id = ? AND hadir = 1 AND substr(tanggal, 1, 7) = ?
            """
            result = db.fetch_data(query, (employee_id, bulan))

        return result[0][0] if result else 0
