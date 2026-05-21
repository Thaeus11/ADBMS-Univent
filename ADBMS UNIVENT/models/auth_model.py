from config import get_connection
from mysql.connector import Error
from werkzeug.security import check_password_hash


class AuthModel:
    def login_student(self, student_number, password):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_student_login", [student_number])
            student = None
            for result in cursor.stored_results():
                row = result.fetchone()
                if row:
                    student = row

            if not student:
                return None 

            if not check_password_hash(student["password_hash"], password):
                return None  

            student.pop("password_hash", None)
            return student

        except Error as e:
            raise RuntimeError(f"Error during student login: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def login_admin(self, username, password):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_admin_login", [username])
            admin = None
            for result in cursor.stored_results():
                row = result.fetchone()
                if row:
                    admin = row

            if not admin:
                return None  

            if not check_password_hash(admin["password_hash"], password):
                return None  

            admin.pop("password_hash", None)
            return admin

        except Error as e:
            raise RuntimeError(f"Error during admin login: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()
