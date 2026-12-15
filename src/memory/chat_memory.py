import json

from ..chat_database import (
    get_connection,
    save_student_profile,
    save_academic_state,
    add_student_grade
)
from .memory_extractor import extract_student_info

def store_message(DATABASE_PATH, conversation_id, user_message, question_type="REGULATION"):
    connection = None
    
    try:
        if question_type == "REGULATION":
            return

        if not user_message or not user_message.strip():
            return
        # Extract student information
        summary_information = extract_student_info(user_message)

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

        # Retrieve existing student memory
        old_memory = get_student_memory(DATABASE_PATH, conversation_id)
        
        # Extract profile and academic state
        new_profile = summary_information.get("profile", {})
        new_academic_state = summary_information.get("academic_state", {})
        new_student_grades = summary_information.get("student_grades", [])

        # Save student profile
        if not isinstance(new_profile, dict):
            new_profile = {}

        if not isinstance(new_academic_state, dict):
            new_academic_state = {}

        if not isinstance(new_student_grades, list):
            new_student_grades = []

        old_profile = old_memory.get("profile", {})

        profile_fields = {
            "first_name",
            "last_name",
            "major",
            "degree",
            "university_name",
            "entry_year",
            "interests",
            "skills",
            "goal"
        }

        profile_data = {}

        for key in profile_fields:
            old_value = old_profile.get(key)
            new_value = new_profile.get(key)

            if key in ("interests", "skills"):
                profile_data[key] = merge_lists(old_value, new_value)
            else:
                if new_value is not None and new_value != "":
                    profile_data[key] = new_value
                elif old_value is not None and old_value != "":
                    profile_data[key] = old_value

        if profile_data:
            save_student_profile(DATABASE_PATH, user_id=user_id,**profile_data)

        old_academic_state = old_memory.get("academic_state", {})

        academic_fields = {
            "current_semester",
            "overall_gpa",
            "academic_year",
            "academic_status"
        }

        academic_data = {}

        for key in academic_fields:
            old_value = old_academic_state.get(key)
            new_value = new_academic_state.get(key)

            if new_value is not None and new_value != "":
                academic_data[key] = new_value
            elif old_value is not None and old_value != "":
                academic_data[key] = old_value

        if academic_data:
            save_academic_state(DATABASE_PATH, user_id=user_id, **academic_data)

        if new_student_grades:
            allowed_grade_fields = {
                "course_name",
                "course_grade",
                "credits",
                "semester",
                "academic_year"
            }

            for grade in new_student_grades:
                if not isinstance(grade, dict):
                    continue

                course_name = grade.get("course_name")

                if not course_name:
                    continue

                # Keep only valid grade fields
                grade_data = {
                    key: value
                    for key, value in grade.items()
                    if key in allowed_grade_fields
                    and value is not None
                    and value != ""
                }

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
                    update_fields = {
                        key: value
                        for key, value in grade_data.items()
                        if key != "course_name"
                    }
                    if update_fields:
                        set_clause = ", ".join(f"{key} = ?" for key in update_fields)

                        connection.execute(
                            f"""
                            UPDATE student_grades
                            SET {set_clause}
                            WHERE id = ? AND user_id = ?
                            """,
                            (
                                *update_fields.values(),
                                existing_grade["id"],
                                user_id
                            )
                        )
                else:
                    connection.execute("""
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
                        grade_data["course_name"],
                        grade_data.get("course_grade"),
                        grade_data.get("credits"),
                        grade_data.get("semester"),
                        grade_data.get("academic_year")
                    ))

            connection.commit()

    except Exception:
        if connection is not None:
            connection.rollback()
        raise

    finally:
        if connection is not None:
            connection.close()

def merge_lists(old_values, new_values):
    old_values = old_values if isinstance(old_values, list) else []
    new_values = new_values if isinstance(new_values, list) else []

    merged = list(old_values)

    existing_values = {
        str(value).strip().casefold()
        for value in merged
        if value is not None
    }

    for value in new_values:
        if value is None or value == "":
            continue

        normalized_value = str(value).strip().casefold()

        if normalized_value not in existing_values:
            merged.append(value)
            existing_values.add(normalized_value)

    return merged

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