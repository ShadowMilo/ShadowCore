from api.lib import gdps
from api.connection import dbConn
from config import *

import time
import re

from pathlib import Path
from flask import Blueprint, request

levelsBP = Blueprint("levels", __name__)
levelsDir = Path("data/levels")
levelsDir.mkdir(parents=True, exist_ok=True)

@levelsBP.route("/uploadGJLevel.php", methods=["POST"])
def uploadGJLevel():
    #obtain the data
    udid = request.form.get("udid")
    username = re.sub(r"[^a-zA-Z0-9 _-]", "", request.form.get("userName")) # prevent sql injections
    secret = request.form.get("secret")
    levelID = int(request.form.get("levelID"))
    levelName = re.sub(r"[^a-zA-Z0-9 _-]", "", request.form.get("levelName"))
    description = re.sub(r"[^a-zA-Z0-9 _-]", "", request.form.get("levelDesc"))
    levelString = request.form.get("levelString")
    levelVersion = int(request.form.get("levelVersion"))
    levelLength = int(request.form.get("levelLength"))
    audioTrack = int(request.form.get("audioTrack"))
    gameVersion = int(request.form.get("gameVersion"))

    # is this a valid query?
    if not gdps.secretCheck(secret):
        return "-1" # no
    else:
        if levelName == "" or levelString == "": # no blank levels or names, also helps with raid prevention
            return "-1" # no
        else:
            if audioTrack < 0 or audioTrack > 6 or gameVersion < 1 or levelLength < 0 or levelLength > 4 or levelVersion < 1 or levelID < 0: # these are invalid values
                return "-1" # no
            else:
                if gdps.queryDB("SELECT isUploadBanned FROM users WHERE udid = %s", (udid,)) == 1: # are they upload banned?
                    return "-1" # yes
                else:
                    now = int(time.time())

                    if levelID == 0: # new level!!
                        if RATE_LIMIT_ENABLED and gdps.queryDB("SELECT COUNT(*) FROM levels WHERE udid = %s AND uploadTime > %s", (udid, now - 60))[0]["COUNT(*)"] >= MAX_UPLOADS_PER_MINUTE:
                            return "-1" # rate limit exceeded
                        returnID = gdps.executeDB("INSERT INTO levels (udid, username, name, description, version, length, audioTrack, gameVersion, timestamp) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)", (udid, username, levelName, description, levelVersion, levelLength, audioTrack, gameVersion, now))
                        
                        # this section is basically updateGJUserName
                        existingUser = gdps.queryDB("SELECT * FROM users WHERE udid = %s", (udid,))

                        if not existingUser: # theyve never played!
                            gdps.executeDB("INSERT INTO users (udid, username, ip) VALUES (%s, %s, %s)", (udid, username, gdps.ipCheck()))

                        else: # theyve played before, check if their username has changed
                            oldName = gdps.queryDB("SELECT username FROM users WHERE udid = %s", (udid,))
                            if username != oldName[0]["username"]:
                                gdps.executeDB("UPDATE users SET username = %s WHERE udid = %s", (username, udid))

                        # save the level
                        (levelsDir / f'{returnID}').write_text(levelString, encoding="utf-8")

                        return str(returnID)
                    else: # updating level
                        if RATE_LIMIT_ENABLED and gdps.queryDB("SELECT COUNT(*) FROM levels WHERE udid = %s AND uploadTime > %s", (udid, now - 60))[0]["COUNT(*)"] >= MAX_UPLOADS_PER_MINUTE:
                            return "-1" # rate limit exceeded

                        oldUDID = gdps.queryDB("SELECT udid FROM levels WHERE udid = %s", (udid,))
                        if oldUDID[0]["udid"] == udid:
                            returnID = gdps.executeDB("UPDATE levels SET username = %s, name = %s, description = %s, version = %s, length = %s, audioTrack = %s, gameVersion = %s, timestamp = %s WHERE levelID = %s", (username, levelName, description, levelVersion, levelLength, audioTrack, gameVersion, now, levelID))
                        else:
                            return "-1" # stop tryna hack levels

                        # this section is basically updateGJUserName
                        existingUser = gdps.queryDB("SELECT * FROM users WHERE udid = %s", (udid,))

                        if not existingUser: # achievement unlocked: how did we get here? this block should never trigger
                            return "-1"

                        else: 
                            oldName = gdps.queryDB("SELECT username FROM users WHERE udid = %s", (udid,))
                            if username != oldName[0]["username"]:
                                gdps.executeDB("UPDATE users SET username = %s WHERE udid = %s", (username, udid))

                        # save the level
                        (levelsDir / f'{int(levelID)}').write_text(levelString, encoding="utf-8")

                        return str(int(levelID))

@levelsBP.route("/getGJLevels.php", methods=["POST"])
def getGJLevels():
    # data
    secret = request.form.get("secret")
    sType = int(request.form.get("type"))
    string = request.form.get("str")
    diff = request.form.get("diff", "-")
    length = request.form.get("len", "-")
    page = int(request.form.get("page"))
    offset = page*10
    params = None

    # why are the defaults for diff and len "-" robtop
    lenVals = gdps.parseFilters(diff)
    diffVals = gdps.parseFilters(length)

    # validity check
    if not gdps.secretCheck(secret):
        return "-1"
    else:
        if page < 0:
            return "-1"
        else:
            if type == 1: # most downloaded
                query = "ORDER BY downloads DESC"
            elif type == 2: # most liked
                query = "ORDER BY likes DESC"
            elif type == 3: # trending
                params = (time,)
                time = int(time.time()) - (7*24*60*60) # days * hours * minutes * seconds
                query = "ORDER BY likes DESC WHERE timestamp > %s"
            elif type == 4: #recent tab
                query = "ORDER BY timestamp DESC"
            elif type == 5: #featured
                query = "ORDER BY featureScore DESC WHERE featureType >= 1"
            else: # generic search
                if string == "":
                    query = "ORDER BY likes DESC"
                elif string.isNumeric:
                    params = (string,)
                    query = "WHERE levelID = %s"
                else:
                    params = (string,)
                    query = "ORDER BY likes DESC WHERE name LIKE %s"
            
            # query .,.,.,.,.
            if params:
                levList = gdps.queryDB(f"SELECT * FROM levels {query} LIMIT %s, 10", (*params, offset))
            else:
                levList = gdps.queryDB(f"SELECT * FROM levels {query} LIMIT %s, 10", (offset,))

            #get total level amount
            rowCount = gdps.queryDB(f"SELECT COUNT(*) AS cnt FROM levels {query}")
            total = rowCount[0]["cnt"] if rowCount else 0

            if not levList:
                return "-1"

            levels = []
            users = {}

            for row in levList:
                # fetch userids
                udid = row['udid']
                if udid not in users:
                    userRows = gdps.queryDB("SELECT userID, username FROM users WHERE udid = %s", (udid,))
                    if userRows:
                        userID = userRows[0]["userID"]
                        username = userRows[0]["username"]
                    else:
                        userID = 0 # oops
                        username = "the backend messed something up sorry"
                    users[udid] = (userID, f"{userID}:{username}")
                
                userID, userEntry = users[udid]
                
                fields = [
                    f"1:{row['levelID']}",
                    f"2:{row['name']}",
                    f"3:{row['description']}",
                    f"5:{row['version']}",
                    f"6:{userID}",
                    f"8:1", # just use 1 for the difficultyDenominator this trend of using 10 for this and multiples of 10 for the rating is bullshit the client handles this just fine anyways and it's simpler and lines up with what the game SENDS anyways, just because robtop's servers send 10 back doesn't mean that GDPSes have to.
                    f"9:{row["rating"]}",
                    f"10:{row['downloads']}",
                    f"12:{row['audioTrack']}",
                    f"13:{row['gameVersion']}",
                    f"14:{row['likes']}",
                    f"15:{row['length']}",
                ]

                levels.append(":".join(fields))

            levelsStr = "|".join(levels)
            usersStr = "|".join(entry for _, entry in users.values())

            # and after all that...
            return f"{levelsStr}#{usersStr}#{total}:{offset}:10"

@levelsBP.route("/downloadGJLevel.php", methods=["POST"])
def downloadGJLevel():
    secret = request.form.get("secret")
    levelID = request.form.get("levelID")
    # technically the client sends an "inc" counter but thats less reliable then checking the actions table

    if not gdps.secretCheck(secret):
        return "-1"
    else:
        downloaded = gdps.queryDB("SELECT COUNT(*) AS cnt FROM actions WHERE type = 1 AND ip = %s AND value = %s", (gdps.ipCheck(), levelID))
        if downloaded[0]["cnt"] == 0: # increment downloads
            gdps.executeDB("UPDATE levels SET downloads = downloads + 1 WHERE levelID = %s", (levelID,))
            gdps.logAction(1, gdps.ipCheck(), levelID)

        # youll never guess where this part comes from

        row = gdps.queryDB("SELECT * FROM levels WHERE levelID = %s", (levelID,))
        # fetch userids
        udid = row[0]['udid']
        userRows = gdps.queryDB("SELECT userID FROM users WHERE udid = %s", (udid,))
        if userRows:
            userID = userRows[0]["userID"]
        else:
            userID = 0 # oops
        
        # ok this part isnt from above
        # fetch level string
        with open(f"data/levels/{levelID}", "r", encoding="utf-8") as f:
            levelString = f.read().strip()

        fields = [
            f"1:{row[0]['levelID']}",
            f"2:{row[0]['name']}",
            f"3:{row[0]['description']}",
            f"4:{levelString}",
            f"5:{row[0]['version']}",
            f"6:{userID}",
            f"8:1", # ill spare you the rant this time around
            f"9:{row[0]["rating"]}",
            f"10:{row[0]['downloads']}",
            f"12:{row[0]['audioTrack']}",
            f"13:{row[0]['gameVersion']}",
            f"14:{row[0]['likes']}",
            f"15:{row[0]['length']}",
        ]

        # and after all that...
        response = ":".join(fields)
        return response