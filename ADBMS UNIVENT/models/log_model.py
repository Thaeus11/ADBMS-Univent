from config import get_connection
from mysql.connector import Error


class LogModel:
    """
    Records every significant user action into the activity_logs table.
    All operations go through stored procedures.
    """

    def log(self, user_type, user_id, user_name, action, description=""):
        """
        Writes one log entry. Called after any significant action.
        user_type  : 'admin' or 'student'
        user_id    : the admin_id or student_id
        user_name  : their full name for readable logs
        action     : short label e.g. 'CREATE_EVENT', 'REGISTER_STUDENT'
        description: longer detail e.g. 'Created event: Web Dev Seminar'
        """
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.callproc("sp_log_activity", [
                user_type, user_id, user_name, action, description
            ])
            connection.commit()
        except Error:
            if connection:
                connection.rollback()
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def get_all_logs(self):
        """Returns all logs ordered by most recent first."""
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_get_activity_logs")
            results = []
            for result in cursor.stored_results():
                results = result.fetchall()
            return results
        except Error as e:
            raise RuntimeError(f"Error fetching logs: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()
