import os
import logging
from pathlib import Path

from flask import Flask, render_template, redirect, url_for, flash, request, session, make_response
from flask_wtf import CSRFProtect
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

from config import Config, config_by_name

db = SQLAlchemy()
migrate = Migrate()
csrf = CSRFProtect()

def create_app(config_name: str | None = None) -> Flask:

    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    app = Flask(__name__, instance_relative_config=True)

    app.config.from_object(config_by_name.get(config_name, Config))

    instance_path = Path(app.instance_path)
    instance_path.mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    from app.forms import ContactForm

    contact_logger = logging.getLogger("contact_form")
    if not contact_logger.handlers:
        log_file = instance_path / "contact.log"
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s"
        )
        file_handler.setFormatter(formatter)
        contact_logger.addHandler(file_handler)
        contact_logger.setLevel(logging.INFO)

    from .users import users
    app.register_blueprint(users)

    from .products import products
    app.register_blueprint(products)
    
    from app.posts import posts_bp
    app.register_blueprint(posts_bp)

    @app.route('/')
    def index():
        return render_template("index.html")

    @app.route('/resume')
    def resume():
        return render_template("resume.html")

    @app.route("/contacts", methods=["GET", "POST"])
    def contacts():
        form = ContactForm()

        if form.validate_on_submit():
            logger = logging.getLogger("contacts")
            if not logger.handlers:
                file_handler = logging.FileHandler("contacts.log", encoding="utf-8")
                file_handler.setLevel(logging.INFO)
                logger.addHandler(file_handler)
                logger.setLevel(logging.INFO)

            logger.info(
                "Contacts form: name=%s, email=%s, phone=%s, subject=%s",
                form.name.data,
                form.email.data,
                form.phone.data,
                form.subject.data,
            )

            flash(f"Форму успішно відправлено. Дякуємо, {form.name.data} ({form.email.data})!", "success")
            return redirect(url_for("contacts"))

        if request.method == "POST" and not form.validate():
            flash("Форма містить помилки. Перевірте поля нижче.", "error")

        return render_template("contacts.html", page_title="Контакти", form=form)

    @app.route("/form")
    def form():
        return render_template("form.html", page_title='Форма')
    
    @app.route('/add_cookie', methods=['POST'])
    def add_cookie():
        if "username" in session:
            key = request.form.get("cookie_key")
            value = request.form.get("cookie_value")
            age = int(request.form.get("cookie_age"))

            response = make_response(redirect(url_for('users.get_profile'))) 
            response.set_cookie(key, value, max_age=age)
            flash(f"Кука '{key}' успішно додана!")
            return response
        
        return redirect(url_for("users.login"))

    @app.route('/delete_cookie_key', methods=['POST'])
    def delete_cookie_key():
        if "username" in session:
            key = request.form.get("del_key")

            response = make_response(redirect(url_for('users.get_profile')))
            response.delete_cookie(key)

            flash(f"Кука '{key}' видалена!")
            return response
            
        return redirect(url_for("users.login"))

    @app.route('/delete_all_cookies')
    def delete_all_cookies():
        if "username" in session:
            response = make_response(redirect(url_for('users.get_profile')))
            for key in request.cookies.keys():
                response.delete_cookie(key)

            flash("Всі куки видалено!")
            return response
            
        return redirect(url_for("users.login"))

    @app.route('/set_theme/<theme>')
    def set_theme(theme):
        if "username" in session:
            response = make_response(redirect(url_for('users.get_profile')))
            response.set_cookie('theme', theme, max_age=30*24*60*60)
            flash(f"Вибрано тему: {theme}")
            return response
            
        return redirect(url_for("users.login"))

    @app.errorhandler(404)
    def not_found(error):
        return render_template("404.html"), 404

    return app