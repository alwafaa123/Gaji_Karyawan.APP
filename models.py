from abc import ABC, abstractmethod
from database import db


class Person(ABC):
    def __init__(self, nama):
        self._nama = nama  # Protected attribute (Encapsulation)

    @abstractmethod
    def get_info(self):
        pass

# 2. Inheritance: Employee mewarisi Person
class Employee(Person):
    def __init__(self, nama, tipe_karyawan, gaji_pokok, employee_id=None):
        super().__init__(nama)
        self.id = employee_id
        self._tipe_karyawan = tipe_karyawan
        self._gaji_pokok = float(gaji_pokok)

    def get_salary_breakdown(self):
        return {
            "gaji_pokok": self._gaji_pokok,
            "tunjangan": 0.0,
            "potongan": 0.0,
            "total": self._gaji_pokok,
        }

    def get_info(self):
        return f"{self._nama} - {self._tipe_karyawan}"

    # Polymorphism: Method ini akan di-override di setiap subclass
    def hitung_gaji(self):
        pass

    # CRUD Operations
    def save(self):
        query = "INSERT INTO employees (nama, tipe_karyawan, gaji_pokok) VALUES (?, ?, ?)"
        cursor = db.execute_query(query, (self._nama, self._tipe_karyawan, self._gaji_pokok))
        if cursor is not None:
            self.id = cursor.lastrowid
        return self.id

# 3. Implementasi Subclass dengan Polymorphism (Method Overriding)
class PermanentEmployee(Employee):
    def hitung_gaji(self):
        return self._gaji_pokok + (self._gaji_pokok * 0.20) - (self._gaji_pokok * 0.05)

    def get_salary_breakdown(self):
        tunjangan = self._gaji_pokok * 0.20
        potongan = self._gaji_pokok * 0.05
        return {
            "gaji_pokok": self._gaji_pokok,
            "tunjangan": tunjangan,
            "potongan": potongan,
            "total": self._gaji_pokok + tunjangan - potongan,
        }

class ContractEmployee(Employee):
    def hitung_gaji(self):
        return self._gaji_pokok + (self._gaji_pokok * 0.10)

    def get_salary_breakdown(self):
        tunjangan = self._gaji_pokok * 0.10
        return {
            "gaji_pokok": self._gaji_pokok,
            "tunjangan": tunjangan,
            "potongan": 0.0,
            "total": self._gaji_pokok + tunjangan,
        }

class HonoraryEmployee(Employee):
    def hitung_gaji(self):
        return self._gaji_pokok

    def get_salary_breakdown(self):
        return {
            "gaji_pokok": self._gaji_pokok,
            "tunjangan": 0.0,
            "potongan": 0.0,
            "total": self._gaji_pokok,
        }

# Factory untuk membuat object sesuai tipe
class EmployeeFactory:
    @staticmethod
    def normalize_tipe(tipe):
        if not isinstance(tipe, str):
            return ""
        value = tipe.strip().lower()
        mapping = {
            "permanent": "Permanent",
            "contract": "Contract",
            "honorary": "Honorary",
        }
        return mapping.get(value, "")

    @staticmethod
    def create_employee(nama, tipe, gaji, employee_id=None):
        tipe_karyawan = EmployeeFactory.normalize_tipe(tipe)
        if tipe_karyawan == "Permanent":
            return PermanentEmployee(nama.strip(), tipe_karyawan, gaji, employee_id)
        if tipe_karyawan == "Contract":
            return ContractEmployee(nama.strip(), tipe_karyawan, gaji, employee_id)
        if tipe_karyawan == "Honorary":
            return HonoraryEmployee(nama.strip(), tipe_karyawan, gaji, employee_id)
        return None