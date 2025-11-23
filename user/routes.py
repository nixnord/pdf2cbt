from flask import redirect, request, render_template, Blueprint, url_for, session
from hashlib import sha256
from user.api import User
from functools import wraps

# use the current module as the blueprint
user = Blueprint('user', __name__)

@user.route("/user/signup/", methods=["GET", "POST"])
def signup():
    '''
    The sign-up page
    It accepts two methods, GET and POST
    if the AJAX delivers a JSON data in POST method from the front-end
    to the back-end (here),
    it invokes the sign_up function to create a new user session.
    If it is a normal GET request then it renders the sign-up page.
    '''
    if request.method == "POST":
        try:
            username = request.form.get("username")
            email = request.form.get("email")
            password = request.form.get("password")
            if password:
                password = sha256(password.encode()).hexdigest()
            user = User(username, email, password)
            return user.sign_up() # return JSON result and http status code
        except Exception as e:
            return {"error":f"Failed to sign up: {e}"}, 400
    else:
        return render_template("signup.html")


def signed_in_only(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get("user"):
            return f(*args, **kwargs)
        else:
            return redirect(url_for("user.signup"))# throws them to login page if not logged in
    return wrapper


@user.route("/user/dashboard/")
@signed_in_only
def dashboard():
    return render_template("dashboard.html")


@user.route("/user/signout/", methods=["POST"])
@signed_in_only
def signout():
    '''
    The sign-out page
    accepts only POST request (because why not)
    from AJAX requests (on sign-out button click)
    '''
    User.signout()
    return redirect(url_for("user.signup"))
