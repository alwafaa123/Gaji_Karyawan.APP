from database import db

class AuthSystem:
    def __init__(self):
        # Menggunakan encapsulation untuk data admin agar tidak bisa diakses langsung
        self.__is_logged_in = False

    def login(self, username, password):
        """
        Melakukan verifikasi login ke database.
        Menerapkan exception handling untuk keamanan.
        """
        try:
            # Query untuk mencari user berdasarkan username dan password
            query = "SELECT * FROM admin WHERE username = ? AND password = ?"
            user = db.fetch_data(query, (username, password))

            if user:
                self.__is_logged_in = True
                print(f"\n[SUKSES] Selamat datang, {username}!")
                return True
            else:
                print("\n[ERROR] Username atau password salah.")
                return False
        except Exception as e:
            print(f"\n[SYSTEM ERROR] Terjadi kesalahan saat login: {e}")
            return False

    def is_authenticated(self):
        """Getter untuk mengecek status login."""
        return self.__is_logged_in

    def logout(self):
        """Reset status login."""
        self.__is_logged_in = False
        print("\n[INFO] Anda telah logout.")

# Instance untuk diimpor ke main.py
auth_system = AuthSystem()