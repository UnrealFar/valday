import flask
import random

app = flask.Flask("dont kill pls")
app.secret_key = "adi"

class d:
    rejects = 0
    accepted = False

nos = [
    ":((",
    "cmmonn duuudee click yyyess",
    "You sure?",
    "Really sureeeee?",
    "Cmonnn onnn plss?",
    "ok fine :/",
    "plssssssss?",
    "one chance plssss",
    ":(",
    "give it a thought 🥲🥲",
    "😭😭😭 plsss",
    "😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭😭plsssssssssssssssssssssssssssssssssssssssss",
]

@app.route("/")
def index():
    if d.rejects:
        nomsg = nos[d.rejects] if len(nos)>d.rejects else random.choice(nos)
    else:
        nomsg = ""
    print("Rejects:", d.rejects)
    return flask.render_template("index.html", rejects = d.rejects, nomsg=nomsg)

@app.route("/rejected")
def rejected():
    d.rejects += 1
    return flask.redirect("/")

@app.route("/accepted")
def accepted():
    d.accepted = True
    return flask.redirect("/lesgoo")

@app.route("/lesgoo")
def lesgoo():
    print("You were rejected", d.rejects, "times")
    print("yay")
    return flask.render_template("accepted.html", rej = d.rejects)

@app.route("/reset")
def reset():
    d.rejects = 0
    d.accepted = False
    return flask.redirect("/")

if __name__ == "__main__":
    app.run("0.0.0.0", port=8080)
