from time import perf_counter

from flask import Flask, request, g
from config import *
from waitress import serve

from api.levels import levelsBP
from api.misc import miscBP
from api.dashboard import dashboardBP

# follows the format major.minor.bugfix.emergency-[a/b/rc]counter-gd[maximum gd version]
SHADOWCORE_VERSION = "1.0.0.0-b1-gd1.02"

app = Flask(__name__)

#gdtt wrapper calls /database as well
app.register_blueprint(levelsBP, url_prefix="/")
app.register_blueprint(levelsBP, url_prefix="/database", name="levels2")
app.register_blueprint(miscBP, url_prefix="/")
app.register_blueprint(miscBP, url_prefix="/database", name="misc2")
app.register_blueprint(dashboardBP, url_prefix="/dashboard")

#force flask to accept gd's stupid headers
@app.before_request
def fixHeaders():
    if request.method == "POST":
        request.environ["CONTENT_TYPE"] = "application/x-www-form-urlencoded"
        request.get_data() # force the server to send a http/1.1 100 Continue code so the client gets on with the data send

@app.get("/")
def homePage():
    return f"This GDPS runs ShadowCore v{SHADOWCORE_VERSION}! <a href=\"/dashboard\">Dashboard</a>"

@app.after_request
def logging(response):
    ms = (time.perf_counter() - getattr(g, 't0', time.perf_counter())) * 1000
    print(f'[{request.method}] {request.path} -> {response.status_code} in {ms:.2f} ({response.get_data(as_text=True)[:60]})') #logs
    return response

#debug shit
import time
@app.before_request
def timer():
    g.t0 = time.perf_counter()
@app.teardown_appcontext
def cleanDBConn(exception=None): 
    # db stuff
    db = g.pop("db", None)

if __name__ == "__main__":
    print("yo")
    serve(app, host="127.0.0.1", port=5000, channel_timeout=1)