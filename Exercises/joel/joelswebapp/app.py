from flask import Flask, request


app = Flask(__name__) # initialising


# @app.route("/greet") # decorator
# def greet():
#     return "Hello, User"


@app.route("/greet/<name>")
def greet(name):
    return f"Good evening, {name}" # str, dict, list


@app.route("/add/<int:a>/<float:b>", methods=["GET", "POST"])
def add(a, b):
    c = float(a) + b
    return str(c)



@app.route("/addemail", methods=["GET", "POST"])
def addemail():
    # GET requests
    # return form
    if request.method == "GET":
        addemailform = """
        <form action="/addemail" method="post">
            <label for="addemail">Add Email Address</label>
            <br/>
            <input type="text" name="addemail" id="addemail">
            <button type="submit">submit</button>
        </form>
        """
        return addemailform

    # POST requests
    # gather the email address that is given by the user
    # save it
    if request.method == "POST":
        email_address = request.form.get("addemail", "")
        with open("useremails.txt", "a+") as f:
            f.write(email_address)
            f.write("\n")
        return f"Hi {email_address}, Greetings"