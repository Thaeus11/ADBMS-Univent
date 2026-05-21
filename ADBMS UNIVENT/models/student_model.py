from config import get_connection
from mysql.connector import Error


class StudentModel:
    def create_student(self, student_number, full_name, email, year_level, course_id, password_hash):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_create_student", [
                student_number, full_name, email, year_level, course_id, password_hash
            ])
            connection.commit()
            student_id = None
            for result in cursor.stored_results():
                row = result.fetchone()
                if row:
                    student_id = row["student_id"]
            return student_id
        except Error as e:
            if connection:
                connection.rollback()
            raise RuntimeError(f"Error creating student: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def get_all_students(self):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_get_all_students")
            results = []
            for result in cursor.stored_results():
                results = result.fetchall()
            return results
        except Error as e:
            raise RuntimeError(f"Error fetching students: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def search_student(self, query):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_search_student", [query])
            results = []
            for result in cursor.stored_results():
                results = result.fetchall()
            return results
        except Error as e:
            raise RuntimeError(f"Error searching students: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def get_courses(self):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_get_courses")
            results = []
            for result in cursor.stored_results():
                results = result.fetchall()
            return results
        except Error as e:
            raise RuntimeError(f"Error fetching courses: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def get_departments(self):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_get_departments")
            results = []
            for result in cursor.stored_results():
                results = result.fetchall()
            return results
        except Error as e:
            raise RuntimeError(f"Error fetching departments: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()
