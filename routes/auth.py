from flask import render_template, request, redirect, url_for
from flask_login import login_user, logout_user
from extensions import app, login_manager
from app.models import Manager


@login_manager.user_loader
def load_user(user_id):
    return Manager.query.get(int(user_id))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = Manager.query.filter_by(username=username).first()
        if user and user.password == password:
            login_user(user)
            return redirect(url_for('index'))
        else:
            return "Invalid username or password"
    return render_template('auth/login.html')


@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))
