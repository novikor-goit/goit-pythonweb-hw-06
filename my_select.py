import logging

from rich.logging import RichHandler
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from db.connection import session_maker
from db.models import Student, Grade, Subject, Group, Teacher


def select_1(db: Session) -> None:
    """Знайти 5 студентів із найбільшим середнім балом з усіх предметів."""
    result = db.execute(
        select(Student, func.avg(Grade.grade).label("average_grade"))
        .join(Grade)
        .group_by(Student.id)
        .order_by(func.avg(Grade.grade).desc())
        .limit(5)
    ).all()
    for row in result:
        logging.info(f"{row.Student.name} has average grade {row.average_grade}")


def select_2(db: Session, subject_name: str) -> None:
    """Знайти студента із найвищим середнім балом з певного предмета."""
    result = db.execute(
        select(Student, Grade.grade)
        .join(Grade)
        .join(Subject)
        .where(Subject.name == subject_name)
        .order_by(Grade.grade.desc())
        .limit(1)
    ).first()
    if result:
        logging.info(
            f"{result.Student.name} has the highest grade {result.grade} in {subject_name}"
        )


def select_3(db: Session, subject_name: str) -> None:
    """Знайти середній бал у групах з певного предмета."""
    result = db.execute(
        select(Group.code, func.avg(Grade.grade).label("average_grade"))
        .select_from(Grade)
        .join(Student)
        .join(Group)
        .where(Grade.subject.has(Subject.name == subject_name))
        .group_by(Group.code)
    ).all()
    logging.info(f"Average grade for '{subject_name}' in groups: {result}")


def select_4(db: Session) -> None:
    """Знайти середній бал на потоці (по всій таблиці оцінок)."""
    result = db.execute(select(func.avg(Grade.grade))).scalar_one()
    logging.info(f"Overall average grade: {result}")


def select_5(db: Session, teacher_name: str) -> None:
    """Знайти які курси читає певний викладач."""
    teacher = db.execute(
        select(Teacher).where(Teacher.name == teacher_name)
    ).scalar_one_or_none()
    if teacher:
        courses = [subject.name for subject in teacher.subjects]
        logging.info(f"Courses taught by {teacher_name}: {courses}")
    else:
        logging.warning(f"Teacher '{teacher_name}' not found.")


def select_6(db: Session, group_code: str) -> None:
    """Знайти список студентів у певній групі."""
    group = db.get(Group, group_code)
    if group:
        students = [student.name for student in group.students]
        logging.info(f"Students in group {group_code}: {students}")
    else:
        logging.warning(f"Group '{group_code}' not found.")


def select_7(db: Session, group_code: str, subject_name: str) -> None:
    """Знайти оцінки студентів у окремій групі з певного предмета."""
    grades = db.execute(
        select(Student.name, Grade.grade, Grade.datetime)
        .join(Grade)
        .join(Subject)
        .join(Group, Student.group_code == Group.code)
        .where(Group.code == group_code)
        .where(Subject.name == subject_name)
    ).all()
    logging.info(f"Grades for {subject_name} in group {group_code}: {grades}")


def select_8(db: Session, teacher_name: str) -> None:
    """Знайти середній бал, який ставить певний викладач зі своїх предметів."""
    avg_grade = db.execute(
        select(func.avg(Grade.grade))
        .join(Subject)
        .join(Teacher)
        .where(Teacher.name == teacher_name)
    ).scalar_one_or_none()
    logging.info(f"Average grade given by {teacher_name}: {avg_grade}")


def select_9(db: Session, student_name: str) -> None:
    """Знайти список курсів, які відвідує певний студент."""
    courses = (
        db.execute(
            select(Subject.name)
            .join(Grade)
            .join(Student)
            .where(Student.name == student_name)
            .distinct()
        )
        .scalars()
        .all()
    )
    logging.info(f"Courses attended by {student_name}: {courses}")


def select_10(db: Session, student_name: str, teacher_name: str) -> None:
    """Список курсів, які певному студенту читає певний викладач."""
    courses = (
        db.execute(
            select(Subject.name)
            .join(Grade)
            .join(Student)
            .join(Teacher, Subject.teacher_id == Teacher.id)
            .where(Student.name == student_name)
            .where(Teacher.name == teacher_name)
            .distinct()
        )
        .scalars()
        .all()
    )
    logging.info(f"Courses for {student_name} taught by {teacher_name}: {courses}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger().handlers = [RichHandler()]

    with session_maker() as session:
        print("\n--- Task 1: 5 students with highest average grade ---")
        select_1(session)

        subject_for_task2 = session.execute(select(Subject).limit(1)).scalar_one()
        print(
            f"\n--- Task 2: Student with highest grade in '{subject_for_task2.name}' ---"
        )
        select_2(session, subject_for_task2.name)

        subject_for_task3 = subject_for_task2
        print(
            f"\n--- Task 3: Average grade for '{subject_for_task3.name}' in groups ---"
        )
        select_3(session, subject_for_task3.name)

        print("\n--- Task 4: Overall average grade ---")
        select_4(session)

        teacher_for_tasks = session.execute(select(Teacher).limit(1)).scalar_one()
        print(f"\n--- Task 5: Courses taught by {teacher_for_tasks.name} ---")
        select_5(session, teacher_for_tasks.name)

        group_for_tasks = session.execute(select(Group).limit(1)).scalar_one()
        print(f"\n--- Task 6: Students in group {group_for_tasks.code} ---")
        select_6(session, group_for_tasks.code)

        subject_for_task7 = subject_for_task2
        print(
            f"\n--- Task 7: Grades for {subject_for_task7.name} in group {group_for_tasks.code} ---"
        )
        select_7(session, group_for_tasks.code, subject_for_task7.name)

        print(f"\n--- Task 8: Average grade by {teacher_for_tasks.name} ---")
        select_8(session, teacher_for_tasks.name)

        student_for_tasks = session.execute(select(Student).limit(1)).scalar_one()
        print(f"\n--- Task 9: Courses attended by {student_for_tasks.name} ---")
        select_9(session, student_for_tasks.name)

        print(
            f"\n--- Task 10: Courses for {student_for_tasks.name} taught by {teacher_for_tasks.name} ---"
        )
        select_10(session, student_for_tasks.name, teacher_for_tasks.name)
