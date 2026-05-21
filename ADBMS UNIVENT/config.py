import mysql.connector
from mysql.connector import Error


class DatabaseConfig:
    HOST = "localhost"
    USER = "root"
    PASSWORD = ""       
    DATABASE = "school_event_db"
    PORT = 3306


def get_connection():
    try:
        connection = mysql.connector.connect(
            host=DatabaseConfig.HOST,
            user=DatabaseConfig.USER,
            password=DatabaseConfig.PASSWORD,
            database=DatabaseConfig.DATABASE,
            port=DatabaseConfig.PORT,
            autocommit=False
        )
        return connection
    except Error as e:
        raise ConnectionError(f"Failed to connect to database: {e}")
