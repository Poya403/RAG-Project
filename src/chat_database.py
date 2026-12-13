import sqlite3
import json
DEFAULT_USER_ID = 1

def get_connection(DATABASE_PATH):
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def initialize_database(DATABASE_PATH):
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = get_connection(DATABASE_PATH)

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL DEFAULT 1,
                title TEXT NOT NULL DEFAULT 'New Chat',
                memory_saved BOOLEAN NOT NULL DEFAULT FALSE,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (user_id)
                REFERENCES users(user_id)
            );

            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
                ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS message_sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id INTEGER NOT NULL,
                content TEXT NOT NULL,

                FOREIGN KEY (message_id)
                REFERENCES messages(id)
                ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS conversation_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                key TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
                ON DELETE CASCADE,

                UNIQUE(conversation_id, key)
            );
            
            CREATE TABLE IF NOT EXISTS student_profiles (
                user_id INTEGER PRIMARY KEY,
                first_name TEXT,
                last_name TEXT,
                major TEXT,
                degree TEXT,
                university_name TEXT,
                entry_year TEXT,
                interests TEXT DEFAULT '[]',
                skills TEXT DEFAULT '[]',
                goal TEXT,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (user_id)
                REFERENCES users(user_id)
                ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS student_academic_state (
                user_id INTEGER PRIMARY KEY,
                current_semester INTEGER,
                overall_gpa REAL,
                academic_year TEXT,
                academic_status TEXT,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (user_id)
                REFERENCES users(user_id)
                ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS student_grades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                course_name TEXT NOT NULL,
                course_grade REAL,
                credits REAL,
                semester INTEGER,
                academic_year TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (user_id)
                REFERENCES users(user_id)
                ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS
            idx_messages_conversation_id
            ON messages(conversation_id);

            CREATE INDEX IF NOT EXISTS
            idx_message_sources_message_id
            ON message_sources(message_id);

            CREATE INDEX IF NOT EXISTS
            idx_conversations_user_id
            ON conversations(user_id);

            CREATE INDEX IF NOT EXISTS
            idx_student_grades_user_id
            ON student_grades(user_id);
        """)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def create_conversation(DATABASE_PATH, title="گفتگو جدید",user_id=DEFAULT_USER_ID):
    connection = get_connection(DATABASE_PATH)


    cursor = connection.execute("""
        INSERT INTO conversations (user_id, title)
        VALUES (?, ?)
    """, (user_id, title))

    conversation_id = cursor.lastrowid

    connection.commit()
    connection.close()
    return conversation_id

def delete_conversation(DATABASE_PATH, conversation_id):
    connection = get_connection(DATABASE_PATH)

    cursor = connection.execute(
        """
        DELETE FROM conversations
        WHERE id = ?
        """, (conversation_id,)
    )

    connection.commit()
    connection.close()
    return cursor.rowcount > 0
    
def rename_conversation(DATABASE_PATH, conversation_id, new_title):
    connection = get_connection(DATABASE_PATH)

    cursor = connection.execute(
        """
        UPDATE conversations
        SET title = ?
        WHERE id = ?
        """,
        (new_title, conversation_id)
    )

    connection.commit()
    connection.close()
    return cursor.rowcount > 0

def save_message(DATABASE_PATH, conversation_id, role, content, sources=None):
    connection = get_connection(DATABASE_PATH)

    cursor = connection.execute(
        """
        INSERT INTO messages (conversation_id, role, content)
        VALUES (?, ?, ?)
        """,
        (conversation_id, role, content)
    )

    message_id = cursor.lastrowid

    if sources:
        for source in sources:
            connection.execute(
                """
                INSERT INTO message_sources (message_id, content)
                VALUES (?, ?)
                """,
                (message_id, source)
            )

    connection.execute(
        """
        UPDATE conversations
        SET updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (conversation_id,)
    )
    connection.commit()
    connection.close()

    return message_id

def get_conversation(DATABASE_PATH, conversation_id):
    connection = get_connection(DATABASE_PATH)

    try:
        conversation = connection.execute(
            """
            SELECT title, user_id
            FROM conversations
            WHERE id = ?
        """, (conversation_id,)).fetchone()

        if conversation is None:
            return None

        messages = connection.execute(
            """
            SELECT id, role, content, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,)
        ).fetchall()

        result_messages = []

        for message in messages:
            message = dict(message)

            sources = connection.execute("""
                SELECT content
                FROM message_sources
                WHERE message_id = ?
                ORDER BY id ASC
            """, (message["id"],)).fetchall()

            message["sources"] = [source["content"] for source in sources]

            result_messages.append(message)

        return {
            "title": conversation["title"],
            "user_id": conversation["user_id"],
            "messages": result_messages
        }

    finally:
        connection.close()

def get_conversations(DATABASE_PATH, user_id=DEFAULT_USER_ID):
    connection = get_connection(DATABASE_PATH)

    cursor = connection.execute(
        """
        SELECT *
        FROM conversations
        WHERE user_id = ?
        ORDER BY updated_at DESC
        """, (user_id,)
    )
    conversations = [dict(row) for row in cursor.fetchall()]
    connection.close()
    return conversations

# Access to tables related to system memory
def get_student_memory(DATABASE_PATH, conversation_id):
    connection = get_connection(DATABASE_PATH)

    try:
        # Get user_id from conversation
        conversation = connection.execute("""
            SELECT user_id
            FROM conversations
            WHERE id = ?
        """, (conversation_id,)).fetchone()

        if conversation is None:
            return {}

        user_id = conversation["user_id"]

        # Get student profile
        profile = connection.execute("""
            SELECT *
            FROM student_profiles
            WHERE user_id = ?
        """, (user_id,)).fetchone()

        # Get academic state
        academic_state = connection.execute("""
            SELECT *
            FROM student_academic_state
            WHERE user_id = ?
        """, (user_id,)).fetchone()

        # Get student grades
        grades = connection.execute("""
            SELECT *
            FROM student_grades
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, (user_id,)).fetchall()

        # Default profile structure
        profile_data = {
            "first_name": None,
            "last_name": None,
            "major": None,
            "degree": None,
            "university_name": None,
            "entry_year": None,
            "interests": [],
            "skills": [],
            "goal": None
        }

        # Fill profile information
        if profile:
            profile = dict(profile)

            profile_data.update({
                key: value
                for key, value in profile.items()
                if key in profile_data and value is not None
            })

            profile_data["interests"] = json.loads(profile_data["interests"] or "[]")
            profile_data["skills"] = json.loads(profile_data["skills"] or "[]")

        # Default academic state structure
        academic_state_data = {
            "current_semester": None,
            "overall_gpa": None,
            "academic_year": None,
            "academic_status": None
        }

        # Fill academic state information
        if academic_state:
            academic_state = dict(academic_state)

            academic_state_data.update({
                key: value
                for key, value in academic_state.items()
                if key in academic_state_data
            })

        # Convert grades to list of dictionaries
        grades_data = [dict(grade) for grade in grades]

        # Final memory structure
        student_memory = {
            "profile": profile_data,
            "academic_state": academic_state_data,
            "student_grades": grades_data
        }

        return student_memory

    finally:
        connection.close()

def save_student_profile(DATABASE_PATH, user_id=DEFAULT_USER_ID, **profile):
    connection = get_connection(DATABASE_PATH)

    try:
        interests = (
            json.dumps(profile["interests"], ensure_ascii=False)
            if "interests" in profile and profile["interests"] is not None
            else None
        )

        skills = (
            json.dumps(profile["skills"], ensure_ascii=False)
            if "skills" in profile and profile["skills"] is not None
            else None
        )

        connection.execute("""
            INSERT INTO student_profiles (
                user_id,
                first_name,
                last_name,
                major,
                degree,
                university_name,
                entry_year,
                interests,
                skills,
                goal
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(user_id) DO UPDATE SET
                first_name = COALESCE(excluded.first_name, first_name),
                last_name = COALESCE(excluded.last_name, last_name),
                major = COALESCE(excluded.major, major),
                degree = COALESCE(excluded.degree, degree),
                university_name = COALESCE(excluded.university_name, university_name),
                entry_year = COALESCE(excluded.entry_year, entry_year),

                interests = CASE
                    WHEN ? THEN excluded.interests
                    ELSE interests
                END,

                skills = CASE
                    WHEN ? THEN excluded.skills
                    ELSE skills
                END,

                goal = COALESCE(excluded.goal, goal),

                updated_at = CURRENT_TIMESTAMP

        """, (
            user_id,
            profile.get("first_name"),
            profile.get("last_name"),
            profile.get("major"),
            profile.get("degree"),
            profile.get("university_name"),
            profile.get("entry_year"),
            interests if interests is not None else "[]",
            skills if skills is not None else "[]",
            profile.get("goal"),

            interests is not None,
            skills is not None
        ))

        connection.commit()

    finally:
        connection.close()

def save_academic_state(DATABASE_PATH, user_id=DEFAULT_USER_ID, **state):
    connection = get_connection(DATABASE_PATH)

    try:
        connection.execute("""
            INSERT INTO student_academic_state (
                user_id,
                current_semester,
                overall_gpa,
                academic_year,
                academic_status
            )
            VALUES (?, ?, ?, ?, ?)

            ON CONFLICT(user_id) DO UPDATE SET
                current_semester = COALESCE(excluded.current_semester, current_semester),
                overall_gpa = COALESCE(excluded.overall_gpa, overall_gpa),
                academic_year = COALESCE(excluded.academic_year, academic_year),
                academic_status = COALESCE(excluded.academic_status, academic_status),
                updated_at = CURRENT_TIMESTAMP
        """, (
            user_id,
            state.get("current_semester"),
            state.get("overall_gpa"),
            state.get("academic_year"),
            state.get("academic_status")
        ))

        connection.commit()

    finally:
        connection.close()
        
def add_student_grade(DATABASE_PATH, user_id=DEFAULT_USER_ID, **grade):
    connection = get_connection(DATABASE_PATH)

    try:
        cursor = connection.execute("""
            INSERT INTO student_grades (
                user_id,
                course_name,
                course_grade,
                credits,
                semester,
                academic_year
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            grade["course_name"],
            grade.get("course_grade"),
            grade.get("credits"),
            grade.get("semester"),
            grade.get("academic_year")
        ))

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()

def update_student_grade(DATABASE_PATH, grade_id, user_id=DEFAULT_USER_ID, **grade):
    connection = get_connection(DATABASE_PATH)

    allowed_fields = {
        "course_name",
        "course_grade",
        "credits",
        "semester",
        "academic_year"
    }

    try:
        updates = {
            key: value
            for key, value in grade.items()
            if key in allowed_fields
        }

        if not updates:
            return False

        set_clause = ", ".join(
            f"{column} = ?" for column in updates
        )

        values = list(updates.values())
        values.extend([grade_id, user_id])

        cursor = connection.execute(
            f"""
            UPDATE student_grades
            SET {set_clause}
            WHERE id = ? AND user_id = ?
            """,
            values
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()

def save_conversation_memory(DATABASE_PATH, conversation_id, key, content):
    connection = get_connection(DATABASE_PATH)

    try:
        connection.execute("""
            INSERT INTO conversation_memory (conversation_id, key, content)
            VALUES (?, ?, ?)
            ON CONFLICT(conversation_id, key)
            DO UPDATE SET
                content = excluded.content
        """, (conversation_id, key, content))

        connection.commit()

    finally:
        connection.close()