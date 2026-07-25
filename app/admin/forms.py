from flask_wtf import FlaskForm
from wtforms import PasswordField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, Length


class CreateStudentForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired(), Length(max=120)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField(
        "Temporary Password", validators=[DataRequired(), Length(min=6)]
    )
    class_level = SelectField(
        "Class",
        choices=[("11", "Class 11"), ("12", "Class 12")],
        validators=[DataRequired()],
    )
    submit = SubmitField("Create Student Account")
