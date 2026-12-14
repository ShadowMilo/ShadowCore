# config values for ShadowCore

# Database connection settings
DB_HOST = "127.0.0.1" # aka localhost
DB_PORT = 3306 # standard for MySQL
DB_NAME = "shadowcore"
DB_USER = "root"
DB_PASSWORD = ""

# Rate-limit settings
RATE_LIMIT_ENABLED = False
MAX_UPLOADS_PER_MINUTE = 5 # max uploads per minute per udid
MAX_LIKES_PER_MINUTE = 10 # max likes per minute per udid

# Level rating settings
INGAME_RATING = False # if True, users with the canRate permission can rate levels using the suggestion button in-game. If False, users must use the website to rate levels.
AUTO_RATE_ENABLED = False # If True, levels will be rated based on the average difficulty after a set amount of ratings.
AUTO_RATE_MODS_ENABLED = False # If True, levels will be rated based on the average difficulty after a set amount of ratings by users with the canSend permission.
AUTO_RATE_THRESHOLD = 10 # The amount of ratings required for a level to be auto-rated.
AUTO_RATE_MODS_THRESHOLD = 5 # The amount of ratings required for a level to be auto-rated by users with the canSend permission.

# security stuff (CHANGE THIS)
IP_SALT = "kjdfhahfiuaewnuofyewgofyugehlufahdlfhdliufhyewluafhwiufuw3yf873wyfiuwehciuwhfiuewhjyguyerfuyfhgsuchraeiufuahfharfy9efio73q4yqhwepifawheilfyap3i4fy4iuaycti4rce4yfiuerfgouiergsougfo834fo4eyf3ahfiua4gfy347gye4hgihg9h34p89hfgi8heriufosiehgfiuerfiuhfhkjdthiu43yt8fhifhkdjgfisuifsif84u9r0yr4iguuiiusueoifhdshfiushuifherusgfsishesfye4oifhuef84849uf8hsehrfbyzdfilewhrigr87er78t874huvryh4iehwyg3riufaew8fyieuzrg"