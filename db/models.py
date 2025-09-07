from sqlalchemy import DateTime, Integer, String, ForeignKey, SmallInteger
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
    validates,
)
from datetime import datetime


class Base(DeclarativeBase): ...


class Student(Base):
    __tablename__ = "students"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    group_code: Mapped[str] = mapped_column(String(15), ForeignKey("groups.code"))
    group: Mapped["Group"] = relationship("Group", back_populates="students")


class Group(Base):
    __tablename__ = "groups"
    code: Mapped[str] = mapped_column(String(15), primary_key=True)
    students: Mapped[list["Student"]] = relationship("Student", back_populates="group")


class Teacher(Base):
    __tablename__ = "teachers"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    subjects: Mapped[list["Subject"]] = relationship(
        "Subject", back_populates="teacher"
    )


class Subject(Base):
    __tablename__ = "subjects"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    teacher_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("teachers.id", ondelete="SET NULL")
    )
    teacher: Mapped["Teacher"] = relationship("Teacher", back_populates="subjects")


class Grade(Base):
    __tablename__ = "grades"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("students.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
    )
    subject_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("subjects.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
    )
    grade: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    datetime: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    student: Mapped["Student"] = relationship("Student")
    subject: Mapped["Subject"] = relationship("Subject")

    @validates("grade")
    def validate_grade(self, key, grade):
        if 1 <= grade <= 100:
            return grade
        raise ValueError("Grade must be between 1 and 100")
