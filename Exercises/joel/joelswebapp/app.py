from flask import Flask


app = Flask(__name__) # initialising


# @app.route("/greet") # decorator
# def greet():
#     return "Hello, User"


@app.route("/greet/<name>")
def greet(name):
    return f"Good evening, {name}"


@app.route("/add/<int:a>/<float:b>", methods=["GET", "POST"])
def add(a, b):
    c = float(a) + b
    return str(c)