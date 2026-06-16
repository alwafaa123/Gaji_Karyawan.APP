import sys
from auth import auth_system
from models import EmployeeFactory
from payroll import PayrollProcessor
from report import ReportManager
from slip_generator import SlipGenerator
from database import db
from attendance import AttendanceManager

def menu_utama():
    while True:
        print("\n=== SISTEM PENGGAJIAN KARYAWAN ===")
        print("1. Kelola Karyawan (CRUD)")
        print("2. Absensi Karyawan")
        print("3. Proses Penggajian")
        print("4. Lihat Laporan")
        print("5. Cetak Slip Gaji")
        print("6. Logout")
        pilihan = input("Pilih menu: ")

        if pilihan == "1":
            menu_karyawan()
        elif pilihan == "2":
            menu_absensi()
        elif pilihan == "3":
            proses_gaji()
        elif pilihan == "4":
            ReportManager.show_payroll_report()
        elif pilihan == "5":
            id_kry = input("Masukkan ID Karyawan untuk slip: ")
            SlipGenerator.cetak_slip(id_kry)
        elif pilihan == "6":
            auth_system.logout()
            break
        else:
            print("Pilihan tidak valid.")

def hapus_karyawan():
    try:
        id_kry = int(input("Masukkan ID karyawan yang berhenti kerja: "))
    except ValueError:
        print("[ERROR] ID karyawan harus berupa angka.")
        return

    data = db.fetch_data("SELECT id, nama FROM employees WHERE id = ?", (id_kry,))
    if not data:
        print("[ERROR] Karyawan dengan ID tersebut tidak ditemukan.")
        return

    emp_id, nama = data[0]
    konfirmasi = input(f"Yakin ingin menghapus karyawan '{nama}' (ID {emp_id}) yang sudah berhenti kerja? [y/N]: ").strip().lower()
    if konfirmasi not in ("y", "yes"):
        print("[INFO] Penghapusan dibatalkan.")
        return

    db.execute_query("DELETE FROM payroll WHERE employee_id = ?", (emp_id,))
    db.execute_query("DELETE FROM employees WHERE id = ?", (emp_id,))
    print("[SUKSES] Karyawan berhasil dihapus.")


def menu_karyawan():
    print("\n-- KELOLA KARYAWAN --")
    print("1. Tambah Karyawan")
    print("2. Lihat Semua Karyawan")
    print("3. Hapus Karyawan (yang berhenti kerja)")
    pilihan = input("Pilih: ")

    if pilihan == "1":
        nama = input("Nama: ").strip()
        tipe = input("Tipe (Permanent/Contract/Honorary): ").strip()
        try:
            gaji = float(input("Gaji Pokok: "))
        except ValueError:
            print("[ERROR] Gaji pokok harus berupa angka.")
            return

        emp = EmployeeFactory.create_employee(nama, tipe, gaji)
        if emp is None:
            print("[ERROR] Tipe karyawan tidak valid. Gunakan Permanent, Contract, atau Honorary.")
            return

        emp.save()
        print("[SUKSES] Karyawan tersimpan dengan ID:", emp.id)
    elif pilihan == "2":
        data = db.fetch_data("SELECT * FROM employees")
        for d in data:
            print(d)
    elif pilihan == "3":
        hapus_karyawan()

def menu_absensi():
    print("\n-- ABSENSI KARYAWAN --")
    print("1. Catat Kehadiran")
    print("2. Lihat Rekap Absensi")
    pilihan = input("Pilih: ")

    if pilihan == "1":
        try:
            id_kry = int(input("Masukkan ID Karyawan: "))
        except ValueError:
            print("[ERROR] ID karyawan harus berupa angka.")
            return

        tanggal = input("Tanggal (YYYY-MM-DD, kosongkan untuk hari ini): ").strip() or None
        hadir = input("Hadir? [y/N]: ").strip().lower() in ("y", "yes")
        try:
            jam_kerja = float(input("Jam kerja (default 8): ") or 8)
        except ValueError:
            print("[ERROR] Jam kerja harus berupa angka.")
            return

        catatan = input("Catatan (opsional): ").strip()
        ok, msg = AttendanceManager.record_attendance(id_kry, tanggal, hadir, jam_kerja, catatan)
        print(f"[{'SUKSES' if ok else 'ERROR'}] {msg}")

    elif pilihan == "2":
        try:
            id_kry = int(input("Masukkan ID Karyawan (kosongkan untuk semua): ") or 0)
        except ValueError:
            print("[ERROR] ID karyawan harus berupa angka.")
            return

        data = AttendanceManager.list_attendance(id_kry if id_kry > 0 else None)
        if not data:
            print("[INFO] Belum ada data absensi.")
            return

        print("\nID | Nama | Tanggal | Hadir | Jam | Catatan")
        for row in data:
            print(f"{row[0]} | {row[1]} | {row[2]} | {'Ya' if row[3] else 'Tidak'} | {row[4]} | {row[5]}")


def proses_gaji():
    try:
        id_kry = int(input("Masukkan ID Karyawan: "))
    except ValueError:
        print("[ERROR] ID karyawan harus berupa angka.")
        return

    data = db.fetch_data("SELECT id, nama, tipe_karyawan, gaji_pokok FROM employees WHERE id = ?", (id_kry,))
    if not data:
        print("[ERROR] Karyawan dengan ID tersebut tidak ditemukan.")
        return

    emp_id, nama, tipe, gaji = data[0]
    emp = EmployeeFactory.create_employee(nama, tipe, gaji, emp_id)
    if emp is None:
        print("[ERROR] Tipe karyawan tidak valid untuk proses gaji.")
        return

    proc = PayrollProcessor(emp)
    detail = proc.calculate_total_salary()
    success, total = proc.process_and_save()
    if success:
        print(f"[SUKSES] Gaji diproses: Rp{total:,.2f}")
        print(f"  - Gaji Pokok   : Rp{detail['gaji_pokok']:,.2f}")
        print(f"  - Tunjangan    : Rp{detail['tunjangan']:,.2f}")
        print(f"  - Potongan     : Rp{detail['potongan']:,.2f}")
        print(f"  - Hari Kerja   : {detail['hari_kerja']}/{detail['hari_kerja_standard']} hari")
    else:
        print("[ERROR] Gagal memproses gaji.")

if __name__ == "__main__":
    print("=== LOGIN ADMIN ===")
    user = input("Username: ")
    pwd = input("Password: ")
    
    if auth_system.login(user, pwd):
        menu_utama()
    else:
        print("Akses ditolak.")
        sys.exit()