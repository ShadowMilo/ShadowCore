from api.lib import gdps
from api.connection import dbConn
from config import *

from random import randint
from html import escape

from pathlib import Path
from flask import Blueprint, request

dashboardBP = Blueprint("dashboard", __name__)

@dashboardBP.route("/", methods=["GET"])
def dashHome():
    # big block of html
    ahaChance = randint(1, 100)
    if ahaChance != 30 or aha == False:
        return """
    <!DOCTYPE html>
    <html>
        <head>
        </head>
        <body>
            <h1>Welcome to the ShadowCore dashboard!</h1>
            <hr>
            <h2>Levels</h2>
            <a href="levels/list">List of Levels</a>
            <hr>
            <h2>Users</h2>
            <a href="users/list">List of users</a>
            <h2>Admin tools</h2>
            <a href="admin">Click me!!</a>
        </body>
    </html>
    """
    else:
        return "aha\naha\naha\naha"

@dashboardBP.route("levels/list", methods=["GET"])
def levelList():
    # ew i hate how this part is done
    levels = gdps.queryDB("SELECT * FROM levels") # get the list of levels
    table = []

    x = 0 # count
    for item in levels:
        levelID = escape(str(levels[x]["levelID"])) # yep yep yep lets wrap this in every function to escape it like its php yep yep yep
        name = escape(levels[x]["name"])
        user = escape(levels[x]["username"])
        downloads = escape(str(levels[x]["downloads"]))
        likes = escape(str(levels[x]["likes"]))
        songID = escape(str(levels[x]["audioTrack"]))
        song = gdps.getSong(songID)
        # make a table row for each level
        concatenation = f"""
                            <tr>
                                <th scope="row">{levelID}</th>
                                <td>{name}</td>
                                <td>{user}</td>
                                <td>{downloads}</td>
                                <td>{likes}</td>
                                <td>{song}</td>
                            </tr>
                        """

        table.append(concatenation)
        x += 1

    # first part of the site
    served = """
    <!DOCTYPE html>
    <html>
        <head>
        <style>
        table, th, td {
        border: 2px solid black;
        }
        th, td {
        padding: 8px;
        }
        </style>
        </head>
        <body>
        <h1>Levels</h1>
            <table>
            <thead>
            <tr>
            <th scope="col">Level ID</th>
            <th scope="col">Level Name</th>
            <th scope="col">Level Creator</th>
            <th scope="col">Downloads</th>
            <th scope="col">Likes</th>
            <th scope="col">Song</th>
            </tr>
            </thead>
            """

    # x is an integer to count for the list
    x = 0
    for i in table:
        table2 = "".join(table[x])
        x += 1
        # tack on each row to the great big string
        served += table2

    # bottom half of the site
    footer = """
              </table>
              <hr>
              <a href="/dashboard">Back</a>
              </body>
              </html>
              """

    served += footer
    return served

@dashboardBP.route("users/list", methods=["GET"])
def userList():
    # ctrl+c, ctrl+v
    users = gdps.queryDB("SELECT * FROM users")
    table = []

    x = 0
    for item in users:
        userID = escape(str(users[x]["userID"]))
        user = escape(users[x]["username"])
        concatenation = f"""
                            <tr>
                                <th scope="row">{userID}</th>
                                <td>{user}</td>
                            </tr>
                        """

        table.append(concatenation)
        x += 1

    served = """
    <!DOCTYPE html>
    <html>
        <head>
        <style>
        table, th, td {
        border: 2px solid black;
        }
        th, td {
        padding: 8px;
        }
        </style>
        </head>
        <body>
        <h1>Users</h1>
            <table>
            <thead>
            <tr>
            <th scope="col">User ID</th>
            <th scope="col">Name</th>
            </tr>
            </thead>
            """

    x = 0
    for i in table:
        table2 = "".join(table[x])
        x += 1
        served += table2

    footer = """
              </table>
              <hr>
              <a href="/dashboard">Back</a>
              </body>
              </html>
              """

    served += footer
    print(served)
    return served

@dashboardBP.route("admin", methods=["GET"])
def adminPanel():
    # big block of html
    return """
    <!DOCTYPE html>
    <html>
        <head>
        </head>
        <body>
            <h1>ADMIN TOOLS</h1>
            <hr>
            <h2>Levels</h2>
            <a href="admin/rate">Rate level</a>
            <hr>
            <h2>Users</h2>
            <a href="admin/ban">Ban user</a>
            <hr>
            <h2>Roles</h2>
            <a href="admin/role/assign>Assign Role</a>
            <a href="/dashboard">Back</a>
        </body>
    </html>
    """

@dashboardBP.route("admin/rate", methods=["GET", "POST"])
def ratePanel():
    if request.method == "GET":
        return """
    <!DOCTYPE html>
    <html>
        <head>
        </head>
        <body>
        <h1>Rate Level</h1>
        <form action="/dashboard/admin/rate" method="POST">
            <input type="number" name="levelID" placeholder="Level ID" required>

            <!-- difficulty dropdown -->
            <select name="difficulty">
                <option value="1">Easy</option>
                <option value="2">Normal</option>
                <option value="3">Hard</option>
                <option value="4">Harder</option>
                <option value="5">Insane</option>
            </select>

            <label><input type="checkbox" name="featured" value="1">Featured</label>
            <input type="number" name="score" placeholder="Feature Score">
            <input type="text" name="password" placeholder="Rating Password" required>
            <input type="number" name="userid" placeholder="User ID" required>

            <button type="submit">Rate Level!</button>
        </form>
        <hr>
            <a href="/dashboard/admin">Back</a>
        </body>
    </html>
            """

    else:
        levelID = int(escape(str(request.form.get("levelID"))))
        userID = int(escape(str(request.form.get("userid"))))
        diff = int(escape(str(request.form.get("difficulty"))))
        score = int(escape(str(request.form.get("score"))))
        password = escape(str(request.form.get("password")))
        featured = 1 if request.form.get("featured") else 0

        if password != RATE_PASSWORD:
            return """
            That's not the password!
            <a href="/dashboard/admin/rate">Back</a>
            """
        if gdps.checkPermission(userID, "canRate") == False:
            return """
            You cannot rate levels.
            <a href="/dashboard/admin/rate">Back</a>
            """

        existance = gdps.queryDB("SELECT * FROM levels WHERE levelID = %s", (levelID,))
        if existance[0]["levelID"]:
            gdps.executeDB("UPDATE levels SET rating = %s, featureScore = %s, featureType = %s WHERE levelID = %s", (diff, score, featured, levelID))
            return """
            Level rated!!!
            <a href="/dashboard/admin/rate">Back</a>
            """
        else:
            return """
            Not a valid level.
            <a href="/dashboard/admin/rate">Back</a>
            """

@dashboardBP.route("admin/ban", methods=["GET", "POST"])
def banPanel():
    if request.method == "GET":
        return """
    <!DOCTYPE html>
    <html>
        <head>
        </head>
        <body>
        <h1>Ban User</h1>
        <form action="/dashboard/admin/ban" method="POST">
            <input type="number" name="userID" placeholder="User ID to ban" required>
            <input type="text" name="password" placeholder="Ban Password" required>
            <input type="number" name="bannerid" placeholder="Your User ID" required>

            <button type="submit">Ban User</button>
        </form>
        <hr>
            <a href="/dashboard/admin">Back</a>
        </body>
    </html>
            """

    else:
        userID = int(escape(str(request.form.get("userID"))))
        bannerID = int(escape(str(request.form.get("bannerid"))))
        password = escape(str(request.form.get("password")))

        if password != RATE_PASSWORD:
            return """
            That's not the password!
            <a href="/dashboard/admin/ban">Back</a>
            """
        if gdps.checkPermission(userID, "canBan") == False:
            return """
            You cannot ban users.
            <a href="/dashboard/admin/ban">Back</a>
            """

        existance = gdps.queryDB("SELECT * FROM users WHERE userID = %s", (userID,))
        if existance[0]["userID"]:
            gdps.executeDB("UPDATE users SET isUploadBanned = 1 WHERE userID = %s", (userID,))
            return """
            User banned.
            <a href="/dashboard/admin/ban">Back</a>
            """
        else:
            return """
            Not a valid user.
            <a href="/dashboard/admin/ban">Back</a>
            """

@dashboardBP.route("admin/role/assign", methods=["GET", "POST"])
def roleAssign():
    if request.method == "GET":
        return """
    <!DOCTYPE html>
    <html>
        <head>
        </head>
        <body>
        <h1>Ban User</h1>
        <form action="/dashboard/admin/ban" method="POST">
            <input type="number" name="userID" placeholder="User ID" required>
            <input type="number" name="roleID" placeholder="Role ID" required>
            <input type="text" name="password" placeholder="Roles Password" required>

            <button type="submit">Assign Role</button>
        </form>
        <hr>
            <a href="/dashboard/admin">Back</a>
        </body>
    </html>
            """

    else:
        userID = int(escape(str(request.form.get("userID"))))
        roleID = int(escape(str(request.form.get("roleID"))))
        password = escape(str(request.form.get("password")))

        if password != RATE_PASSWORD:
            return """
            That's not the password!
            <a href="/dashboard/role/assign">Back</a>
            """

        existance = gdps.queryDB("SELECT * FROM users WHERE userID = %s", (userID,))
        if existance[0]["userID"]:
            existing = gdps.queryDB("SELECT roles FROM users WHERE userID = %s", (userID,))

            existing2 = existing[0]["roles"] or ""
            roles = [x for x in existing2.split(",") if x]
            newRole = str(roleID)

            if newRole not in roles:
                roles.append(newRole)

            updatedRoles = ",".join(roles)

            gdps.executeDB("UPDATE users SET roles = %s WHERE userID = %s", (updatedRoles, userID))
            return """
            User banned.
            <a href="/dashboard/admin/ban">Back</a>
            """
        else:
            return """
            Not a valid user.
            <a href="/dashboard/role/assign">Back</a>
            """