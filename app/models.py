from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")  # 'admin' or 'student'
    class_level = db.Column(db.String(10), nullable=True)  # '11' or '12', null for admin
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    attempts = db.relationship("QuizAttempt", backref="student", lazy=True)

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    @property
    def is_admin(self):
        return self.role == "admin"

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"


class Subject(db.Model):
    __tablename__ = "subjects"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)  # Physics, Chemistry, Maths, Astronomy

    topics = db.relationship("Topic", backref="subject", lazy=True)

    def __repr__(self):
        return f"<Subject {self.name}>"


class Topic(db.Model):
    __tablename__ = "topics"

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)  # e.g. "Trigonometry", "Stellar Distances"
    class_level = db.Column(db.String(10), nullable=False)  # '11' or '12'
    description = db.Column(db.Text, nullable=True)

    questions = db.relationship("Question", backref="topic", lazy=True)

    def __repr__(self):
        return f"<Topic {self.name}>"


class Question(db.Model):
    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True)
    topic_id = db.Column(db.Integer, db.ForeignKey("topics.id"), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    difficulty = db.Column(db.String(20), default="medium")  # easy / medium / hard
    hint_text = db.Column(db.Text, nullable=True)
    explanation_text = db.Column(db.Text, nullable=True)  # detailed problem-solving panel content

    options = db.relationship(
        "Option", backref="question", lazy=True, cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Question {self.id}: {self.question_text[:40]}>"


class Option(db.Model):
    __tablename__ = "options"

    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id"), nullable=False)
    option_text = db.Column(db.String(255), nullable=False)
    is_correct = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f"<Option {self.option_text} correct={self.is_correct}>"


class QuizAttempt(db.Model):
    __tablename__ = "quiz_attempts"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    topic_id = db.Column(db.Integer, db.ForeignKey("topics.id"), nullable=False)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)
    score = db.Column(db.Integer, default=0)
    total_questions = db.Column(db.Integer, default=0)

    topic = db.relationship("Topic")
    answers = db.relationship(
        "AttemptAnswer", backref="attempt", lazy=True, cascade="all, delete-orphan"
    )

    @property
    def accuracy_pct(self):
        if not self.total_questions:
            return 0
        return round((self.score / self.total_questions) * 100, 1)

    def __repr__(self):
        return f"<QuizAttempt {self.id} student={self.student_id} score={self.score}/{self.total_questions}>"


class AttemptAnswer(db.Model):
    __tablename__ = "attempt_answers"

    id = db.Column(db.Integer, primary_key=True)
    attempt_id = db.Column(db.Integer, db.ForeignKey("quiz_attempts.id"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id"), nullable=False)
    selected_option_id = db.Column(db.Integer, db.ForeignKey("options.id"), nullable=True)
    is_correct = db.Column(db.Boolean, default=False)
    answered_at = db.Column(db.DateTime, default=datetime.utcnow)

    question = db.relationship("Question")
    selected_option = db.relationship("Option")

    def __repr__(self):
        return f"<AttemptAnswer q={self.question_id} correct={self.is_correct}>"
