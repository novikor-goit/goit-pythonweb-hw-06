import random

from faker import Faker
from sqlalchemy.orm import Session

from db.models import Student
from models import Student, Teacher, Subject, Grade, Group
from connection import session_maker


class Seed:
    NUMBER_OF_STUDENTS = random.randint(30, 50)
    NUMBER_OF_GROUPS = 3
    NUMBER_OF_SUBJECTS = random.randint(5, 8)
    NUMBER_OF_TEACHERS = random.randint(3, 5)
    MAX_GRADES_PER_STUDENT = 20

    def __init__(self, db: Session):
        self.fake = Faker()

    def execute(self, db: Session):
        self.__seed_groups(db)
        self.__seed_teachers(db)
        self.__seed_students(db)
        self.__seed_subjects(db)
        self.__seed_grades(db)

    def __seed_groups(self, db: Session):
        for _ in range(Seed.NUMBER_OF_GROUPS):
            group = Group(code=self.fake.bothify(text="??-##"))
            db.add(group)

    def __seed_teachers(self, db: Session):
        for _ in range(Seed.NUMBER_OF_TEACHERS):
            teacher = Teacher(name=self.fake.name(), email=self.fake.email())
            db.add(teacher)

    def __seed_students(self, db: Session):
        groups = db.query(Group).all()
        for _ in range(Seed.NUMBER_OF_STUDENTS):
            student = Student(
                name=self.fake.name(),
                email=self.fake.email(),
                group=random.choice(groups),
            )
            db.add(student)

    def __seed_subjects(self, db: Session):
        teachers = db.query(Teacher).all()
        for _ in range(Seed.NUMBER_OF_SUBJECTS):
            subject = Subject(
                name=self.fake.catch_phrase(), teacher=random.choice(teachers)
            )
            db.add(subject)

    def __seed_grades(self, db: Session):
        students = db.query(Student).all()
        subjects = db.query(Subject).all()
        student: Student
        for student in students:
            for _ in range(random.randint(1, Seed.MAX_GRADES_PER_STUDENT)):
                grade = Grade(
                    student=student,
                    subject=random.choice(subjects),
                    grade=random.randint(60, 100),
                    datetime=self.fake.date_time_between(
                        start_date="-1y", end_date="now"
                    ),
                )
                db.add(grade)


if __name__ == "__main__":
    with session_maker() as session:
        seed = Seed(session)
        seed.execute(session)
        session.commit()
