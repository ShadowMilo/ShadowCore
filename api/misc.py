from api.lib import gdps
from api.connection import dbConn
from config import *

from pathlib import Path
from flask import Blueprint, request

miscBP = Blueprint("misc", __name__)

@miscBP.route("/likeGJLevel.php", methods=["POST"])
def likeGJLevel():
    secret = request.form.get("secret")
    levelID = request.form.get("levelID")

    if not gdps.secretCheck(secret):
        return "-1"
    else:
        if not levelID or not levelID.isdigit():
            return "-1"
        else:
            levelID = int(levelID)
            ip = gdps.ipCheck()
            liked = gdps.queryDB("SELECT COUNT(*) AS cnt FROM actions WHERE type = 2 AND ip = %s", (gdps.ipCheck(),))
            if liked[0]["cnt"] == 0: # they havent liked it
                gdps.executeDB("UPDATE levels SET likes = likes + 1 WHERE levelID = %s", (levelID,))
                gdps.logAction(2, gdps.ipCheck(), levelID)
                return "1"
            else: # stop likebotting
                return "-1"

@miscBP.route("/rateGJLevel.php", methods=["POST"])
def rateGJLevel():
    print("Here's what I got:", dict(request.form))
    secret = request.form.get("secret")
    levelID = int(request.form.get("levelID"))
    diff = int(request.form.get("rating"))

    if not gdps.secretCheck(secret):
        return "-1"
    else:
        # validity check
        if not levelID  or not diff or levelID < 0 or diff < 1 or diff > 5:
            return "-1"
        else:
            ip = gdps.ipCheck()
            udid = gdps.getUDIDFromIP(ip)
            userID = gdps.getUserID(udid)
            if gdps.checkPermission(userID, "canSend"): # they a moderator!!
                gdps.executeDB("INSERT INTO sends (levelID, rating, udid) VALUES (%s, %s, %s)", (levelID, diff, udid))
                return "1"
            else: # normal person
                gdps.executeDB("INSERT INTO nonmodsends (levelID, rating, udid) VALUES (%s, %s, %s)", (levelID, diff, udid))
                return "1"
