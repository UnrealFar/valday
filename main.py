import flask
import random
import json
from zoneinfo import ZoneInfo
from datetime import datetime
from typing import Any

app = flask.Flask("dont kill pls")


x = print
def print(*args, **kwargs):
    x(*args, **kwargs)
    with open("logfile","a") as lf:
        d = datetime.utcnow()
        d.astimezone(ZoneInfo('Asia/Kolkata'))
        t = d.strftime("%m/%d/%Y, %H:%M:%S")
        lf.write(f"{t}: {' '.join([str(i) for i in args])}\n")

class d:
    rejects = 0
    accepted = False
    fr: Any = None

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
    if d.accepted:
        return "the website has self destructed just for safety"
    print("Rejects:", d.rejects)
    return flask.render_template("index.html", rejects =d.rejects, nos=json.dumps(nos))

@app.route("/rejected")
def rejected():
    d.rejects += 1
    return str(d.rejects)

@app.route("/accepted")
def accepted():
    return flask.redirect("/lesgoo")

@app.route("/lesgoo")
def lesgoo():
    if d.accepted:
        return "the website has self destructed just for safety"
    d.accepted = True
    print("You were rejected", d.rejects, "times")
    print("yay")
    if d.rejects==0:
        print("HOLY SHIT SHE DIDNT REJECT YOU LESGOO!!!")
    return flask.render_template("accepted.html", rej = d.rejects)

@app.route("/fr")
def fr():
    d.fr = True
    print("HOLY SHIT FR SHE MEANT IT!!!! LESGOOO!!")
    return """
    YO WHAT NO WAY(i didnt make a page for this cuz i wasnt expecting this)
    WELL THANKS FOR MAKING MY DAY(WHOLE LIFE ACTUALLY LESGOOOOO)
    unless- u clicked that second yes by accident too- in that case dm and tell me that-
    """

@app.route("/notfr")
def notfr():
    d.fr = False
    print("WELL SHE DIDNT MEAN IT :( BUT YEAH COOL SITE IG")
    return flask.redirect("/")

@app.route("/reset")
def reset():
    d.rejects = 0
    d.accepted = False
    d.fr = None
    return flask.redirect("/")

@app.route("/her_answer")
def her_answer():
    """This route returns whether she said yes or no"""
    if d.accepted is False:
        return "she hasn't accepted yet"
    f = None
    if d.fr is None:
        f = "she hasn't clicked on fr"
    elif d.fr is True:
        f = "SHE SAID YES"
    elif d.fr is False:
        f = "better luck next time dude she said no"
    ans = f"""<h1>SHE SAID YES</h1>
    Was the answer for real? <b>{f}</b>
    How many times she say no? <b>{d.rejects}</b>
    """
    return ans

if __name__ == "__main__":
    app.run("0.0.0.0", port=8080)
