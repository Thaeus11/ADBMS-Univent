from config import get_connection
from mysql.connector import Error


class AnalyticsModel:
    def get_all_events_for_picker(self):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_get_all_events")
            results = []
            for result in cursor.stored_results():
                results = result.fetchall()
            return results
        except Error as e:
            raise RuntimeError(f"Error fetching events: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def get_total_by_event(self, event_id):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_analytics_total_by_event", [event_id])
            result_val = 0
            for result in cursor.stored_results():
                row = result.fetchone()
                if row:
                    result_val = row["total_registrations"]
            return result_val
        except Error as e:
            raise RuntimeError(f"Error fetching total: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def get_by_department_event(self, event_id):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_analytics_by_department_event", [event_id])
            results = []
            for result in cursor.stored_results():
                results = result.fetchall()
            return results
        except Error as e:
            raise RuntimeError(f"Error fetching department analytics: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def get_by_year_event(self, event_id):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_analytics_by_year_event", [event_id])
            results = []
            for result in cursor.stored_results():
                results = result.fetchall()
            return results
        except Error as e:
            raise RuntimeError(f"Error fetching year level analytics: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def get_by_course_event(self, event_id):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_analytics_by_course_event", [event_id])
            results = []
            for result in cursor.stored_results():
                results = result.fetchall()
            return results
        except Error as e:
            raise RuntimeError(f"Error fetching course analytics: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def get_attended_count(self, event_id):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_analytics_attended_count", [event_id])
            result_val = 0
            for result in cursor.stored_results():
                row = result.fetchone()
                if row:
                    result_val = row["attended_count"]
            return result_val
        except Error as e:
            raise RuntimeError(f"Error fetching attended count: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()
