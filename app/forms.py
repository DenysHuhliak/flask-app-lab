from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Regexp


class ContactForm(FlaskForm):
    name = StringField(
        "Name",
        validators=[
            DataRequired(message="Ім'я є обов'язковим"),
            Length(min=4, max=10, message="Ім'я має містити від 4 до 10 символів"),
        ],
    )

    email = StringField(
        "Email",
        validators=[
            DataRequired(message="Email є обов'язковим"),
            Email(message="Введіть коректну адресу email"),
        ],
    )

    phone = StringField(
        "Phone",
        validators=[
            DataRequired(message="Телефон є обов'язковим"),
            Regexp(r"^\+380\d{9}$", message="Формат номеру: +380 і 9 цифр (наприклад, +380988888888)"),
        ],
    )

    subject = SelectField(
        "Subject",
        choices=[
            ("consultation", "Консультація"),
            ("order", "Замовлення послуг"),
            ("cooperation", "Співпраця"),
            ("other", "Інше"),
        ],
        validators=[DataRequired(message="Оберіть тему звернення")],
    )

    message = TextAreaField(
        "Message",
        validators=[
            DataRequired(message="Повідомлення є обов'язковим"),
            Length(max=500, message="Повідомлення не повинно перевищувати 500 символів"),
        ],
    )

    submit = SubmitField("Надіслати")

class LoginForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[
            DataRequired(message="Поле обов'язкове")
        ]
    )
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message="Поле обов'язкове"),
            Length(min=4, max=10, message="Пароль має бути від 4 до 10 символів"),
        ]
    )
    remember = BooleanField("Запам'ятати мене")
    submit = SubmitField("Надіслати")