from flask import Flask, render_template
from uuid import uuid4
from hashlib import sha256
from datetime import timedelta


app = Flask(__name__)
app.secret_key = sha256((uuid4().hex).encode()).hexdigest()

# register client endpoints to the main app
from user.routes import user
app.register_blueprint(user)

@app.route("/")
@app.route("/home")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
