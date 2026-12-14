import json

from .chat_database import (
    get_connection,
    get_conversation,
    save_student_profile,
    save_academic_state,
    add_student_grade
)
from .memory_extractor import extract_student_info


def store_messages(DATABASE_PATH, conversation_id, question_type="REGULATION"):
    connection = None
    
    try:
        if question_type == "REGULATION":
            return
        
        # Get conversation information
        conversation = get_conversation(DATABASE_PATH,conversation_id)

        if conversation is None:
            return

        messages = conversation["messages"]

        # Extract only information from the student's message and store it in memory.
        user_messages = [message for message in messages if message.get("role") == "user"]

        if not user_messages:
            return
        # Extract student information
        summary_information = extract_student_info(user_messages)

        if not isinstance(summary_information, dict):
            return

        # Get user_id associated with conversation
        connection = get_connection(DATABASE_PATH)

        result = connection.execute("""
            SELECT user_id
            FROM conversations
            WHERE id = ?
        """, (conversation_id,)).fetchone()

        if result is None:
            return

        user_id = result["user_id"]

        connection.close()
        connection = None

        # Extract profile and academic state
        profile = summary_information.get("profile", {})
        academic_state = summary_information.get("academic_state", {})
        student_grades = summary_information.get("student_grades", [])

        # Save student profile
        if isinstance(profile, dict) and profile:
            profile_data = {
                key: value
                for key, value in profile.items()
                if value is not None and value != ""
            }

            # Avoid overwriting existing lists with empty lists
            for key in ("interests", "skills"):
                if not profile_data.get(key):
                    profile_data.pop(key, None)

            if profile_data:
                save_student_profile(DATABASE_PATH, user_id=user_id, **profile_data)

        # Save academic state
        if isinstance(academic_state, dict) and academic_state:
            academic_data = {
                key: value
                for key, value in academic_state.items()
                if value is not None and value != ""
            }

            if academic_data:
                save_academic_state(DATABASE_PATH, user_id=user_id, **academic_data)

        # Save student grades
        if isinstance(student_grades, list):
            connection = get_connection(DATABASE_PATH)

            for grade in student_grades:

                if not isinstance(grade, dict):
                    continue

                course_name = grade.get("course_name")

                if not course_name:
                    continue

                # Check for an existing grade
                existing_grade = connection.execute("""
                    SELECT id
                    FROM student_grades
                    WHERE user_id = ?
                    AND course_name = ?
                    AND semester IS ?
                    AND academic_year IS ?
                """, (
                    user_id,
                    course_name,
                    grade.get("semester"),
                    grade.get("academic_year")
                )).fetchone()

                if existing_grade:
                    # Update existing grade
                    fields = {
                        key: value
                        for key, value in grade.items()
                        if key in {
                            "course_name",
                            "course_grade",
                            "credits",
                            "semester",
                            "academic_year"
                        }
                        and value is not None
                    }

                    if fields:
                        set_clause = ", ".join(f"{key} = ?" for key in fields)

                        connection.execute(
                            f"""
                            UPDATE student_grades
                            SET {set_clause}
                            WHERE id = ? AND user_id = ?
                            """,
                            (
                                *fields.values(),
                                existing_grade["id"],
                                user_id
                            )
                        )

                else:
                    # Insert new grade
                    add_student_grade(DATABASE_PATH, user_id=user_id, **grade)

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
        # Get user_id from conversation
        conversation = connection.execute("""
            SELECT user_id
            FROM conversations
            WHERE id = ?
        """, (conversation_id,)).fetchone()

        if conversation is None:
            return {}

        user_id = conversation["user_id"]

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

        # Get student profile
        profile = connection.execute("""
            SELECT *
            FROM student_profiles
            WHERE user_id = ?
        """, (user_id,)).fetchone()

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

        # Get academic state
        academic_state = connection.execute("""
            SELECT *
            FROM student_academic_state
            WHERE user_id = ?
        """, (user_id,)).fetchone()

        if academic_state:

            academic_state = dict(academic_state)

            academic_state_data.update({
                key: value
                for key, value in academic_state.items()
                if key in academic_state_data
            })

        # Get student grades
        grades = connection.execute("""
            SELECT
                course_name,
                course_grade,
                credits,
                semester,
                academic_year
            FROM student_grades
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, (user_id,)).fetchall()

        grades_data = [
            dict(grade)
            for grade in grades
        ]

        # Final memory structure
        return {
            "profile": profile_data,
            "academic_state": academic_state_data,
            "student_grades": grades_data
        }

    finally:
        connection.close()