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


@app.route("/listemails", methods=["GET"])
def listemails():

    if request.method == "GET":
        emails = []
        with open("useremails.txt", "r") as f:
            emails = f.readlines()

        # <ul><li></li></ul>
        # 

        # output_string = "<ul>"
        # for email in emails:
        #     output_string = output_string + "<li>"
        #     output_string = output_string + email.strip("\n")
        #     output_string = output_string + "</li>"

        # output_string = output_string + "</ul>"

        return emails # str, list, dict


def checkemail(emailaddress):
    """
    checks emailaddress in "useremails.txt" file
    """
    with open("useremails.txt", "r") as f:
        emails = f.readlines()
        for email in emails:
            if emailaddress.strip("\n") == email.strip("\n"):
                return True
        return False

        
@app.route("/deletemail", methods=["GET", "POST"])
def deletemail():
    if request.method == "GET":
        deletemailform = """
        <form action="/deletemail" method="post">
            <label for="deletemail">Give Email Address you want to delete</label>
            <br/>
            <input type="text" name="deletemail" id="deletemail">
            <button type="submit">submit</button>
        </form>
        """
        return deletemailform

    if request.method == "POST":
        deletemailaddress = request.form.get("deletemail", "")
        if checkemail(deletemailaddress):
            pass
        else:
            return f"{deletemailaddress} doesn't exist"