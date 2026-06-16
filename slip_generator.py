from database import db
from datetime import datetime


class SlipGenerator:
    @staticmethod
    def cetak_slip(employee_id):
        """Membuat file slip gaji untuk karyawan tertentu."""
        try:
            employee_id = int(employee_id)
        except (TypeError, ValueError):
            print("[ERROR] ID karyawan tidak valid.")
            return

        employee = db.fetch_data(
            "SELECT id, nama, tipe_karyawan, gaji_pokok FROM employees WHERE id = ?",
            (employee_id,),
        )
        if not employee:
            print("[ERROR] Karyawan tidak ditemukan.")
            return

        emp_id, nama, tipe, gaji_pokok = employee[0]
        payroll = db.fetch_data(
            """
            SELECT total_gaji, gaji_pokok, tunjangan, potongan, hari_kerja, hari_kerja_standard, tanggal
            FROM payroll WHERE employee_id = ? ORDER BY id DESC LIMIT 1
            """,
            (emp_id,),
        )

        if not payroll:
            print("[ERROR] Belum ada data gaji untuk karyawan ini.")
            return

        total_gaji, gaji_pokok, tunjangan, potongan, hari_kerja, hari_kerja_standard, tanggal = payroll[0]
        file_name = f"slip_gaji_{emp_id}_{nama.replace(' ', '_').lower()}.txt"
        content = f"""========================================
         SLIP GAJI KARYAWAN
========================================
ID Karyawan   : {emp_id}
Nama          : {nama}
Tipe          : {tipe}
Gaji Pokok    : Rp{float(gaji_pokok):,.2f}
Tunjangan     : Rp{float(tunjangan):,.2f}
Potongan      : Rp{float(potongan):,.2f}
Hari Kerja    : {int(hari_kerja)}/{int(hari_kerja_standard)} hari
Total Gaji    : Rp{float(total_gaji):,.2f}
Tanggal       : {tanggal}
Cetak Pada    : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
========================================
Terima kasih atas dedikasi Anda.
"""

        try:
            with open(file_name, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"[SUKSES] Slip gaji berhasil disimpan ke {file_name}")
        except OSError as exc:
            print(f"[ERROR] Gagal menyimpan slip gaji: {exc}")
