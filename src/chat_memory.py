from .chat_database import get_connection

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