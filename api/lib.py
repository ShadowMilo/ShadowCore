from config import *
from api.connection import dbConn
from flask import request
import hashlib

class ShadowCore:
    def __init__(self):
        pass

    def queryDB(self, sql: str, params: tuple = None):
        # executes a query on the database and returns the results
        with dbConn().cursor() as cursor:
            cursor.execute(sql, params)
            return list(cursor.fetchall())

    def executeDB(self, sql: str, params: tuple = None):
        # executes a query on the db, returns either the last inserted id or the number of affected rows
        with dbConn().cursor() as cursor:
            cursor.execute(sql, params)
            if sql.strip().upper().startswith("INSERT"):
                return cursor.lastrowid
            else:
                return cursor.rowcount

    def getDBAndReturnLatestRow(self, sql: str, params: tuple = None):
        # executes a query on the db and returns the last row
        with dbConn().cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchone()

    def ipCheck(self) -> str:
        # gets the ip address of the user
        if request.headers.getlist("X-Forwarded-For"):
            raw = request.headers.getlist("X-Forwarded-For")[0]
        else:
            raw = request.remote_addr
        return hashlib.sha256(f"{IP_SALT}:{raw}".encode("utf-8")).hexdigest()

    def logAction(self, actionType: int, ip: str, value: int):
        # logs an action to the database
        self.executeDB("INSERT INTO actions (type, ip, value) VALUES (%s, %s, %s)", (actionType, ip, value))

    def getUDID(self, userID: int) -> str:
        # gets the udid of a user from the database
        result = self.queryDB("SELECT udid FROM users WHERE userID = %s", (userID,))
        if result:
            return result[0]["udid"]
        else:
            return "no UDID associated with this userID"

    def getUDIDFromIP(self, ip: str) -> str:
        # gets the udid of a user from the database using their ip address
        result = self.queryDB("SELECT udid FROM users WHERE ip = %s", (ip,))
        if result:
            return result[0]["udid"]
        else:
            return "no UDID associated with this IP"

    def getUserID(self, udid: str) -> int:
        result = self.queryDB("SELECT userID FROM users WHERE udid = %s", (udid,))
        if result:
            return result[0]["userID"]
        else:
            return "no userID associated with this UDID"

    def checkPermission(self, userID: int, permission: str) -> bool:
        # checks if a user has a certain permission
        # block sql injections
        if not permission.isidentifier():
            return False

        # get roles list
        roleRow = self.queryDB("SELECT roles FROM users WHERE userID = %s", (userID,))
        if not roleRow or not roleRow[0].get("roles"):
            return False

        # determine permissiona of role
        rolesList = str(roleRow[0]["roles"]).split(",")
        for role in rolesList:
            role = role.strip()
            if not role:
                continue
            result = self.queryDB(f'SELECT `{permission}` FROM roles WHERE roleID = %s', (role,))
            if result and result[0].get(permission) == 1:
                return True

        return False

    def secretCheck(self, secret: str) -> bool:
        # ye olde Wmfd2893gb7
        if secret == "Wmfd2893gb7":
            return True
        else:
            return False

    def parseFilters(self, raw: str):
        # kill robtop
        cleaned = str(raw or "").replace("-", "").strip()
        return [int(x) for x in cleaned.split(",") if x.strip().isdigit()]

    def getSong(self, songID: str) -> str:
        if songID == 0:
            return "Stereo Madness"
        elif songID == 1:
            return "Back on Track"
        elif songID == 2:
            return "Polargeist"
        elif songID == 3:
            return "Dry Out"
        elif songID == 4:
            return "Base After Base"
        elif songID == 5:
            return "Cant Let Go"
        elif songID == 6:
            return "Jumper"
        else:
            return "custom song" # if using custom song, then plaese add the custom song values here

gdps = ShadowCore()