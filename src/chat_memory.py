from .chat_database import get_connection, get_conversation
from .memory_extractor import extract_student_info

def toggle_memory_saved(DATABASE_PATH, conversation_id):
    connection = get_connection(DATABASE_PATH)

    try:
        cursor = connection.execute("""
            UPDATE conversations
            SET memory_saved = NOT memory_saved
            WHERE id = ?
        """, (conversation_id,))

        if cursor.rowcount == 0:
            return None
        
        connection.commit()

        result = connection.execute("""
            SELECT memory_saved
            FROM conversations
            WHERE id = ?
        """, (conversation_id,)).fetchone()

        return bool(result["memory_saved"])
    finally:
        connection.close()

def store_messages(DATABASE_PATH, conversation_id):
    connection = None
    try: 
        conversation = get_conversation(DATABASE_PATH, conversation_id)

        if conversation is None or (not conversation["memory_saved"]):
            return
        
        messages = conversation["messages"]
        
        summary_information = extract_student_info(messages)
        if not isinstance(summary_information, dict):
            return

        connection = get_connection(DATABASE_PATH)
        
        for key, value in summary_information.items():
            if value is None or value == "":
                continue

            connection.execute("""
                INSERT INTO memory(conversation_id, key, content)
                VALUES(?, ?, ?)

                ON CONFLICT(conversation_id, key)
                DO UPDATE SET
                    content = excluded.content
            """, (conversation_id, key, str(value)))

        connection.commit()
    except Exception:
        if connection is not None:
            connection.rollback()
        raise
    finally:
        if connection is not None:
            connection.close()

def get_student_memory(DATABASE_PATH, conversation_id):
    connection = get_connection(DATABASE_PATH)

    try:
        result = connection.execute(
            """
            SELECT memory_saved
            FROM conversations
            WHERE id = ?
            """,
            (conversation_id,)
        ).fetchone()

        if not result or not result["memory_saved"]:
            return {}

        rows = connection.execute(
            """
            SELECT key, content
            FROM memory
            WHERE conversation_id = ?
            """,
            (conversation_id,)
        ).fetchall()

        return {
            row["key"]: row["content"]
            for row in rows
        }

    finally:
        connection.close()

