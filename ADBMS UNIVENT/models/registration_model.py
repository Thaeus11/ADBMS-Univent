from config import get_connection
from mysql.connector import Error


class RegistrationModel:
    def register_student(self, student_id, event_id):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            args = [student_id, event_id, ""]
            result_args = cursor.callproc("sp_register_student", args)
            connection.commit()
            return result_args[2]
        except Error as e:
            if connection:
                connection.rollback()
            raise RuntimeError(f"Error registering student: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def cancel_registration(self, student_id, event_id):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            args = [student_id, event_id, ""]
            result_args = cursor.callproc("sp_cancel_registration", args)
            connection.commit()
            return result_args[2]
        except Error as e:
            if connection:
                connection.rollback()
            raise RuntimeError(f"Error cancelling registration: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def mark_attended(self, registration_id):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_mark_attended", [registration_id])
            connection.commit()
            rows_affected = 0
            for result in cursor.stored_results():
                row = result.fetchone()
                if row:
                    rows_affected = row.get("rows_affected", 0)
            return rows_affected
        except Error as e:
            if connection:
                connection.rollback()
            raise RuntimeError(f"Error marking attended: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def get_event_registrations(self, event_id):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_get_event_registrations", [event_id])
            results = []
            for result in cursor.stored_results():
                results = result.fetchall()
            return results
        except Error as e:
            raise RuntimeError(f"Error fetching registrations: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def get_student_registrations(self, student_id):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_get_student_registrations", [student_id])
            results = []
            for result in cursor.stored_results():
                results = result.fetchall()
            return results
        except Error as e:
            raise RuntimeError(f"Error fetching student registrations: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def get_event_availability(self, event_id):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_get_event_availability", [event_id])
            availability = None
            for result in cursor.stored_results():
                rows = result.fetchall()
                if rows:
                    availability = rows[0]
            return availability
        except Error as e:
            raise RuntimeError(f"Error fetching availability: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()
