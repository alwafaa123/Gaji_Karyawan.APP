from database import db

class ReportManager:
    @staticmethod
    def show_payroll_report():
        """Menampilkan ringkasan laporan penggajian di terminal."""
        query = """
        SELECT e.nama, e.tipe_karyawan, p.total_gaji, p.gaji_pokok, p.tunjangan, p.potongan,
               p.hari_kerja, p.hari_kerja_standard, p.tanggal
        FROM payroll p
        JOIN employees e ON p.employee_id = e.id
        ORDER BY p.tanggal DESC
        """
        data = db.fetch_data(query)
        
        print("\n" + "="*50)
        print("LAPORAN PENGGAJIAN KARYAWAN")
        print("="*50)
        print(f"{'Nama':<15} | {'Tipe':<12} | {'Hadir':<5} | {'Gaji':<12} | {'Tanggal'}")
        print("-"*70)

        for row in data:
            hari_kerja = row[6] if len(row) > 6 else 0
            total = row[2] if len(row) > 2 else 0
            print(f"{row[0]:<15} | {row[1]:<12} | {hari_kerja:>5} hari | Rp{total:,.2f} | {row[8]}")
        print("="*50 + "\n")

    @staticmethod
    def generate_slip_gaji(nama_karyawan, total_gaji):
        """Menghasilkan slip gaji dalam bentuk file .txt."""
        file_name = f"slip_{nama_karyawan.replace(' ', '_')}.txt"
        content = f"""
        ========================================
             SLIP GAJI KARYAWAN
        ========================================
        Nama Karyawan : {nama_karyawan}
        Total Gaji    : Rp{total_gaji:,.2f}
        Tanggal Cetak : {db.fetch_data('SELECT CURRENT_TIMESTAMP')[0][0]}
        ========================================
        Terima kasih atas dedikasi Anda.
        """
        
        try:
            with open(file_name, "w") as f:
                f.write(content)
            print(f"\n[SUKSES] Slip gaji berhasil disimpan ke {file_name}")
        except IOError as e:
            print(f"\n[ERROR] Gagal menyimpan slip gaji: {e}")

# Penjelasan visual alur pelaporan data
#