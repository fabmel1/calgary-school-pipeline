# Faker Data Generation

import random
from datetime import date
from faker import Faker

fake = Faker('en_CA')

def generate_calgary_students(count: int = 500) -> list[dict]:
    """Generate synthetic student data for Calgary schools"""
    students = []

    # Calgary Quadrants
    quadrants = ["NE", "NW", "SE", "SW"]

    for _ in range(count):
        # Calgary area codes
        phone_prefix = random.choice(["403", "587", "780"])
        local_number = fake.numerify("###-####")

        student = {
            "student_id": f"YYC-{1000 + _}",
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "birth_date": fake.date_of_birth(minimum_age=5, maximum_age=18).isoformat(),
            "grade": random.randint(1, 12),
            "section": random.choice(["A", "B", "C", "D"]),
            "quadrant": random.choice(quadrants),
            "guardian_contact": {
                "name": fake.name(),
                "phone": f"+1-{phone_prefix}-{local_number}",
                "email": fake.email()
            },
            "city": "Calgary",
            "province": "AB",
            "enrollment_date": date.today().isoformat()
        }
        students.append(student)
    return students