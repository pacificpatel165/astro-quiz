import json
from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(
        db.String(20), nullable=False, default="student"
    )  # 'admin' or 'student'
    class_level = db.Column(
        db.String(10), nullable=True
    )  # '11' or '12', null for admin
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
    name = db.Column(
        db.String(80), unique=True, nullable=False
    )  # Physics, Chemistry, Maths, Astronomy

    topics = db.relationship("Topic", backref="subject", lazy=True)

    def __repr__(self):
        return f"<Subject {self.name}>"


class Topic(db.Model):
    __tablename__ = "topics"

    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)
    name = db.Column(
        db.String(120), nullable=False
    )  # e.g. "Trigonometry", "Stellar Distances"
    class_level = db.Column(db.String(10), nullable=False)  # '11' or '12'
    description = db.Column(db.Text, nullable=True)
    content_tier = db.Column(
        db.String(20), nullable=True
    )  # 'strong' / 'medium' / 'current' - drives the dropdown tag

    # --- Rich learning content (added for the "modernized" learning flow) ---
    motivation_text = db.Column(db.Text, nullable=True)  # 🌟 "Why should I learn this?"
    curiosity_hook = db.Column(
        db.Text, nullable=True
    )  # legacy single-hook field (kept, unused by new UI)
    curiosity_questions_json = db.Column(
        db.Text, nullable=True
    )  # 🤔 JSON list of open reflection questions
    concept_explanation_json = db.Column(
        db.Text, nullable=True
    )  # 📖 JSON list of [{"title":..., "text":...}] narrative steps
    topic_diagram_svg = db.Column(
        db.Text, nullable=True
    )  # 📊 topic-level overview diagram
    gallery_images_json = db.Column(
        db.Text, nullable=True
    )  # 🖼 JSON list of [{"url":..., "caption":..., "credit":...}]
    references_json = db.Column(
        db.Text, nullable=True
    )  # 📚 JSON list of [{"title":..., "url":..., "category":...}]
    space_mission_title = db.Column(
        db.String(200), nullable=True
    )  # 🚀 e.g. "Gaia Mission"
    space_mission_text = db.Column(db.Text, nullable=True)
    space_mission_url = db.Column(db.String(500), nullable=True)
    mission_fun_fact = db.Column(db.Text, nullable=True)
    challenge_question_text = db.Column(
        db.Text, nullable=True
    )  # 🎯 reasoning question (not MCQ)
    challenge_answer_text = db.Column(db.Text, nullable=True)
    challenge_reasoning_text = db.Column(db.Text, nullable=True)

    questions = db.relationship("Question", backref="topic", lazy=True)
    flashcards = db.relationship(
        "FlashCard",
        backref="topic",
        lazy=True,
        order_by="FlashCard.order_index",
        cascade="all, delete-orphan",
    )

    def _parse_json(self, field_value):
        if not field_value:
            return []
        try:
            return json.loads(field_value)
        except (json.JSONDecodeError, TypeError):
            return []

    def get_references(self):
        return self._parse_json(self.references_json)

    def get_curiosity_questions(self):
        return self._parse_json(self.curiosity_questions_json)

    def get_concept_explanation_steps(self):
        return self._parse_json(self.concept_explanation_json)

    def get_gallery_images(self):
        return self._parse_json(self.gallery_images_json)

    def __repr__(self):
        return f"<Topic {self.name}>"


class FlashCard(db.Model):
    """Simple front/back recall card for quick revision - shown before
    the graded MCQ quiz, not scored."""

    __tablename__ = "flashcards"

    id = db.Column(db.Integer, primary_key=True)
    topic_id = db.Column(db.Integer, db.ForeignKey("topics.id"), nullable=False)
    front_text = db.Column(db.Text, nullable=False)
    back_text = db.Column(db.Text, nullable=False)
    order_index = db.Column(db.Integer, default=0)

    def __repr__(self):
        return f"<FlashCard {self.id}: {self.front_text[:30]}>"


class Question(db.Model):
    __tablename__ = "questions"

    id = db.Column(db.Integer, primary_key=True)
    topic_id = db.Column(db.Integer, db.ForeignKey("topics.id"), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    difficulty = db.Column(db.String(20), default="medium")  # easy / medium / hard
    hint_text = db.Column(db.Text, nullable=True)
    explanation_text = db.Column(
        db.Text, nullable=True
    )  # detailed problem-solving panel content

    # --- Rich learning content ---
    diagram_svg = db.Column(
        db.Text, nullable=True
    )  # 📊 inline SVG diagram, shown with explanation
    image_url = db.Column(
        db.String(500), nullable=True
    )  # 🖼 real-world space image (NASA/Wikimedia etc.)
    image_caption = db.Column(db.String(300), nullable=True)
    image_credit = db.Column(
        db.String(200), nullable=True
    )  # attribution - required for NASA/most sources
    is_challenge = db.Column(
        db.Boolean, default=False
    )  # 🎯 marks this as a bonus/harder challenge question
    question_type = db.Column(
        db.String(20), nullable=True
    )  # 'fun_fact' / 'application' / 'tricky' / None (standard)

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
    attempt_id = db.Column(
        db.Integer, db.ForeignKey("quiz_attempts.id"), nullable=False
    )
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id"), nullable=False)
    selected_option_id = db.Column(
        db.Integer, db.ForeignKey("options.id"), nullable=True
    )
    is_correct = db.Column(db.Boolean, default=False)
    answered_at = db.Column(db.DateTime, default=datetime.utcnow)

    question = db.relationship("Question")
    selected_option = db.relationship("Option")

    def __repr__(self):
        return f"<AttemptAnswer q={self.question_id} correct={self.is_correct}>"


class QuestionFeedback(db.Model):
    """A student's question/feedback about a specific MCQ - submitted from
    the quiz question page itself. One-directional (student -> admin), no
    threading."""

    __tablename__ = "question_feedback"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey("questions.id"), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_resolved = db.Column(db.Boolean, default=False)

    student = db.relationship("User")
    question = db.relationship("Question")

    def __repr__(self):
        return f"<QuestionFeedback {self.id} student={self.student_id} q={self.question_id}>"


class TopicFeedback(db.Model):
    """A student's overall/general feedback about a topic - submitted from
    a dedicated feedback page reached from the topic intro page, for
    anything not tied to one specific question. One-directional
    (student -> admin), no threading."""

    __tablename__ = "topic_feedback"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    topic_id = db.Column(db.Integer, db.ForeignKey("topics.id"), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_resolved = db.Column(db.Boolean, default=False)

    student = db.relationship("User")
    topic = db.relationship("Topic")

    def __repr__(self):
        return (
            f"<TopicFeedback {self.id} student={self.student_id} topic={self.topic_id}>"
        )
