from database import db
from datetime import datetime
from attendance import AttendanceManager

class PayrollProcessor:
    def __init__(self, employee):
        """
        Inisialisasi dengan objek karyawan (bisa Permanent, Contract, atau Honorary).
        """
        self.employee = employee

    def calculate_total_salary(self):
        """
        Melakukan perhitungan gaji total berdasarkan absensi dan aturan gaji karyawan.
        """
        if self.employee is None:
            return 0.0

        breakdown = self.employee.get_salary_breakdown()
        hari_kerja = AttendanceManager.count_present_days(getattr(self.employee, 'id', 0))
        hari_kerja_standard = 22

        if hari_kerja <= 0:
            ratio = 1.0
        else:
            ratio = min(1.0, hari_kerja / hari_kerja_standard)

        total_gaji = round(float(breakdown['total']) * ratio, 2)
        return {
            'total_gaji': total_gaji,
            'gaji_pokok': round(float(breakdown['gaji_pokok']), 2),
            'tunjangan': round(float(breakdown['tunjangan']), 2),
            'potongan': round(float(breakdown['potongan']), 2),
            'hari_kerja': hari_kerja,
            'hari_kerja_standard': hari_kerja_standard,
            'ratio': ratio,
        }

    def process_and_save(self):
        """
        Menyimpan hasil perhitungan gaji ke database SQLite.
        """
        detail = self.calculate_total_salary()
        total_gaji = detail['total_gaji']
        tanggal = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        employee_id = getattr(self.employee, 'id', None)
        if employee_id is None:
            data = db.fetch_data("SELECT id FROM employees WHERE nama = ?", (self.employee._nama,))
            if data:
                employee_id = data[0][0]

        if employee_id is None:
            return False, 0

        query = """
            INSERT INTO payroll (
                employee_id, total_gaji, gaji_pokok, tunjangan, potongan,
                hari_kerja, hari_kerja_standard, tanggal
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        db.execute_query(
            query,
            (
                employee_id,
                total_gaji,
                detail['gaji_pokok'],
                detail['tunjangan'],
                detail['potongan'],
                detail['hari_kerja'],
                detail['hari_kerja_standard'],
                tanggal,
            ),
        )
        return True, total_gaji

    @staticmethod
    def get_payroll_history():
        """
        Mengambil riwayat penggajian untuk laporan.
        """
        query = """
        SELECT e.nama, p.total_gaji, p.tanggal 
        FROM payroll p 
        JOIN employees e ON p.employee_id = e.id
        """
        return db.fetch_data(query)