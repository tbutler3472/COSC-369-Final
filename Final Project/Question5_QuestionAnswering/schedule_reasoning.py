from pathlib import Path
from datetime import datetime
from itertools import combinations
import json
import re

BASE_DIR = Path(__file__).resolve().parent


# Convert military time to AM/PM
def format_times(text):
    def convert(match):
        value = match.group(0)
        parts = value.split(":")
        hour = int(parts[0])
        minute = int(parts[1])

        period = "AM" if hour < 12 else "PM"
        hour = hour % 12 or 12

        return f"{hour}:{minute:02d} {period}"

    return re.sub(
        r"\b(?:[01]?\d|2[0-3]):[0-5]\d"
        r"(?::[0-5]\d)?\b(?!\s*[AP]M)",
        convert,
        str(text),
        flags=re.IGNORECASE
    )


# Convert time to minutes
def time_minutes(value):
    value = str(value).strip().upper()

    for pattern in [
        "%H:%M:%S", "%H:%M", "%I:%M %p", "%I %p"
    ]:
        try:
            time = datetime.strptime(value, pattern)
            return time.hour * 60 + time.minute
        except ValueError:
            continue

    return None


# Expand abbreviated weekdays
def get_days(value):
    value = str(value).strip().lower()

    names = [
        "monday", "tuesday", "wednesday",
        "thursday", "friday", "saturday", "sunday"
    ]

    found = {day for day in names if day in value}

    if found:
        return found

    mapping = {
        "m": "monday",
        "t": "tuesday",
        "w": "wednesday",
        "r": "thursday",
        "f": "friday",
        "s": "saturday",
        "u": "sunday"
    }

    value = value.replace("th", "r")

    value = re.sub(r"[\s,/-]", "", value)

    if not value or any(letter not in mapping for letter in value):
        return set()

    return {mapping[letter] for letter in value}


class ScheduleReasoning:

    # Load extracted facts
    def __init__(self):
        with open(
            BASE_DIR / "learned_facts.json",
            encoding="utf-8"
        ) as file:
            facts = json.load(file)

        self.courses = [
            record["fields"]
            for record in facts
            if record["section"] == "Sheet1"
        ]

        self.faculty = [
            record["fields"]
            for record in facts
            if record["section"] == "Faculty_Info"
        ]

    # Find matching professors
    def find_faculty(self, question):
        matches = []

        for faculty in self.faculty:
            name = faculty.get("Professor", "")
            surname = name.split(",")[0].strip()

            if surname and re.search(
                r"\b" + re.escape(surname) + r"\b",
                question,
                re.IGNORECASE
            ):
                matches.append(faculty)

        return matches

    # Find matching course sections
    def find_courses(self, question):
        course_ids = re.findall(
            r"\b[A-Z]{3,5}\s*\d{3}(?:\.\d+)?\b",
            question.upper()
        )

        matches = []

        for course in self.courses:
            identifier = course.get(
                "ID", ""
            ).upper().replace(" ", "")

            for course_id in course_ids:
                course_id = course_id.replace(" ", "")

                if (
                    identifier == course_id
                    or identifier.startswith(course_id + ".")
                ):
                    matches.append(course)
                    break

        return matches

    # Find courses taught by a professor
    def professor_courses(self, professor):
        surname = professor.split(",")[0].strip()

        return [
            course for course in self.courses
            if re.search(
                r"\b" + re.escape(surname) + r"\b",
                course.get("Instructor 2025", ""),
                re.IGNORECASE
            )
        ]

    # Find evening classes
    def evening_courses(self, threshold=18 * 60):
        results = []

        for course in self.courses:
            start = time_minutes(course.get("Begin", ""))

            if start is not None and start >= threshold:
                results.append(course)

        return results

    # Find overlapping teaching schedules
    def find_conflicts(self):
        conflicts = []

        for first, second in combinations(self.courses, 2):
            instructor1 = first.get("Instructor 2025", "")
            instructor2 = second.get("Instructor 2025", "")

            name1 = re.sub(r"\s+", "", instructor1.lower())
            name2 = re.sub(r"\s+", "", instructor2.lower())

            if not name1 or name1 != name2:
                continue

            common_days = (
                get_days(first.get("Days", ""))
                & get_days(second.get("Days", ""))
            )

            if not common_days:
                continue

            start1 = time_minutes(first.get("Begin", ""))
            end1 = time_minutes(first.get("End", ""))

            start2 = time_minutes(second.get("Begin", ""))
            end2 = time_minutes(second.get("End", ""))

            if None in (start1, end1, start2, end2):
                continue

            if max(start1, start2) < min(end1, end2):
                conflicts.append({
                    "professor": instructor1,
                    "first_course": first.get("ID", ""),
                    "second_course": second.get("ID", ""),
                    "days": sorted(common_days),
                    "first_schedule": format_times(
                        f"{first.get('Begin', '')} - "
                        f"{first.get('End', '')}"
                    ),
                    "second_schedule": format_times(
                        f"{second.get('Begin', '')} - "
                        f"{second.get('End', '')}"
                    )
                })

        return conflicts

    # Check faculty availability
    def check_availability(self, faculty, question):
        requested_days = {
            day for day in [
                "monday", "tuesday", "wednesday",
                "thursday", "friday", "saturday", "sunday"
            ]
            if day in question.lower()
        }

        office_days = get_days(
            faculty.get("Office Days (sample)", "")
        )

        hours = faculty.get("Office Hours (sample)", "")

        if not office_days or not hours:
            return "Office availability is not provided."

        if requested_days and not requested_days <= office_days:
            return "Requested day is outside the listed office days."

        time_match = re.search(
            r"\b\d{1,2}(?::\d{2})?\s*(?:AM|PM)\b",
            question,
            re.IGNORECASE
        )

        if "noon" in question.lower():
            requested_time = 12 * 60

        elif time_match:
            requested_time = time_minutes(
                time_match.group(0)
            )

        else:
            if requested_days:
                return (
                    "Requested day is a listed sample office day. "
                    "No specific meeting time was provided."
                )

            return "No specific meeting time was provided."

        parts = re.split(r"\s*[-–]\s*", hours)

        if len(parts) != 2:
            return "Office hours could not be interpreted."

        start = time_minutes(parts[0])
        end = time_minutes(parts[1])

        if None in (start, end, requested_time):
            return "Meeting time could not be interpreted."

        if start <= requested_time < end:
            return (
                "Requested time is within the listed sample "
                "office hours. Appointment requirements still apply."
            )

        return "Requested time is outside the listed office hours."

    # Collect relevant facts and calculated results
    def analyze(self, question):
        results = {}
        lower = question.lower()

        faculty = self.find_faculty(question)
        courses = self.find_courses(question)

        if faculty:
            results["matching_faculty"] = faculty

            if re.search(
                r"\b(teach|teaches|teaching|courses|classes)\b",
                lower
            ):
                results["professor_courses"] = [
                    course
                    for person in faculty
                    for course in self.professor_courses(
                        person["Professor"]
                    )
                ]

            if re.search(
                r"\b(meet|available|visit|appointment|"
                r"office|speak|stop by)\b",
                lower
            ):
                results["availability_checks"] = [
                    {
                        "professor": person["Professor"],
                        "result": self.check_availability(
                            person, question
                        )
                    }
                    for person in faculty
                ]

        if courses:
            results["matching_course_sections"] = courses

        if re.search(
            r"\b(evening|night|after 6)\b", lower
        ):
            results["evening_courses"] = self.evening_courses()

        if re.search(
            r"\b(conflict|conflicts|overlap|overlapping|"
            r"double.booked)\b",
            lower
        ):
            results["potential_schedule_conflicts"] = (
                self.find_conflicts()
            )

        return results
