from . import users
from flask import render_template, url_for, request, redirect, session, flash
from app.forms import LoginForm

@users.route('/hi/')
@users.route('/hi/<string:name>')
def greetings(name=None):
    if name is None:
        name = ""
    name = name.upper()
    age = request.args.get("age", 0, type=int)
    return render_template("hi.html", name=name, age=age)

@users.route('/admin')
def admin():
    to_url = url_for("users.greetings", name="administrator", age=45, _external=True)
    print(to_url)
    return redirect(to_url)

@users.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data
        remember = form.remember.data

        if username == "admin" and password == "secret":
            session["username"] = username 
            
            msg = "Вхід виконано успішно."
            if remember:
                msg += " (опція 'запамʼятати' увімкнена)"
            flash(msg, "success")
            return redirect(url_for("users.get_profile"))
        else:
            flash("Невірний логін або пароль!", "error")
            return redirect(url_for("users.login"))

    if request.method == "POST" and not form.validate():
        flash("Перевірте правильність заповнення форми.", "error")

    return render_template("login.html", form=form)

@users.route("/profile", methods=["GET"])
def get_profile():
    if "username" not in session:
        flash("Спочатку увійдіть у систему!", "error")
        return redirect(url_for("users.login"))
    
    username_value = session["username"]
    theme = request.cookies.get('theme', 'light')

    return render_template("profile.html", user=username_value, cookies=request.cookies, theme=theme)

@users.route('/logout')
def logout():
    session.pop('username', None)
    flash("Ви вийшли з системи.", "success")

    return redirect(url_for('users.login'))