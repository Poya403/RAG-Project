from pathlib import Path
from chat_database import get_connection

def migrate_database(connection):

    # columns = connection.execute(
    #     "PRAGMA table_info(conversations)"
    # ).fetchall()

    # column_names = [column["name"] for column in columns]

    # if "key" not in column_names:
    #     connection.execute("""
    #         ALTER TABLE memory
    #         ADD COLUMN key TEXT
    #     """)

    connection.execute("""
            Delete from messages
            where id=399
         """)
    connection.commit()

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "data" / "chat_history.db"
connection = get_connection(DATABASE_PATH)
migrate_database(connection)