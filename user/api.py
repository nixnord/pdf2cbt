from flask import Flask, session, jsonify
from uuid import uuid4

class User:

    def __init__(self, username, email, password):
        self.username = username
        self.email = email
        self.password = password

    def start_session(self):
        # starts a session where the session data is stored on the server
        # side to keep track of private requests made by user
        session["user"] = self.username

    def sign_up(self):
        user = {
            "_id": uuid4().hex,
            "username": self.username,
            "email": self.email,
            "password": self.password,
        }
        self.start_session()
        return jsonify(user), 200
    # start the user session and return the json result with a success HTTP code (200)
    
    @staticmethod
    def signout():
        # signs out of the user from the current session
        if session:
            session.clear()

    