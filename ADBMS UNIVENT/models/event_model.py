from config import get_connection
from mysql.connector import Error


class EventModel:
    def get_all_events(self):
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

    def get_event_by_id(self, event_id):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_get_event_by_id", [event_id])
            event = None
            for result in cursor.stored_results():
                rows = result.fetchall()
                if rows:
                    event = rows[0]
            return event
        except Error as e:
            raise RuntimeError(f"Error fetching event {event_id}: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def create_event(self, event_name, description, event_date, event_time,
                     venue_name, category_id, max_attendees, organizer):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_create_event", [
                event_name, description, event_date, event_time,
                venue_name, category_id, max_attendees, organizer
            ])
            connection.commit()
            event_id = None
            for result in cursor.stored_results():
                row = result.fetchone()
                if row:
                    event_id = row["event_id"]
            return event_id
        except Error as e:
            if connection:
                connection.rollback()
            raise RuntimeError(f"Error creating event: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def update_event(self, event_id, event_name, description, event_date, event_time,
                     venue_name, category_id, max_attendees, organizer, status):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_update_event", [
                event_id, event_name, description, event_date, event_time,
                venue_name, category_id, max_attendees, organizer, status
            ])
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
            raise RuntimeError(f"Error updating event: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def delete_event(self, event_id):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_delete_event", [event_id])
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
            raise RuntimeError(f"Error deleting event: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()

    def get_categories(self):
        connection = None
        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.callproc("sp_get_categories")
            results = []
            for result in cursor.stored_results():
                results = result.fetchall()
            return results
        except Error as e:
            raise RuntimeError(f"Error fetching categories: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()
