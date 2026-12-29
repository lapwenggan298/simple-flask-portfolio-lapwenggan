import functools
import psycopg

from flask import (
    Blueprint, flash, g, redirect, render_template, request, session, url_for
)

from werkzeug.security import check_password_hash, generate_password_hash

from FoliosAndBlogs.db import get_db

# Based mostly from flaskr guide/tutorial project
bp = Blueprint('auth', __name__, url_prefix = '/auth')

# Routes and Function Based Viewws
# User Registration
@bp.route('/register', methods=('GET','POST'))
def register():
        if request.method == "POST":
            username = request.form['username']
            password = request.form['password']
            db = get_db()
            error = None

            if not username:
                error = "Username is required."
            elif not password:
                error = "Password is required."

            if error is None:
                try:
                    db.execute(
                        "INSERT INTO creator (username, password) VALUES (%s, %s)",
                        (username, generate_password_hash(password)),
                    )
                    db.commit()
                except psycopg.errors.UniqueViolation:
                    error = f"User {username} is already registered."
                else:
                    return redirect(url_for("auth.login"))

            flash(error)

        return render_template('auth/register.html')

# User Log-in
@bp.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        error = None
        user = db.execute(
            "SELECT * FROM creator WHERE username = %s", (username,)
        ).fetchone()

        if user is None:
            error = "Incorrect username."
        elif not check_password_hash(user['password'], password):
            error = "Incorrect password."

        if error is None:
            session.clear()
            session['user_id'] = user['id']
            return redirect(url_for('index'))

        flash(error)

    return render_template('auth/login.html')

# User logout
@bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# Ensure/check that user is logged in
@bp.before_app_request
def load_logged_in_user():
    user_id = session.get('user_id')

    if user_id is None:
        g.user = None
    else:
        g.user = get_db().execute(
            'SELECT * FROM creator WHERE id = %s', (user_id,)
        ).fetchone()

# Require Authentication decorator.
# Require Authentication in Other Views
def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for('auth.login'))

        return view(**kwargs)

    return wrapped_view