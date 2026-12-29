# ShadowCore v1.0.0.0-b1-GD1.02
An open-source Geometry Dash Private Server (GDPS) emulator!
Written entirely in Python using Flask and PyMySQL!
# FEATURES
- 1.0 level upload/download
- Level searching
- Level liking
- Requesting difficulty
- Moderator's requests go to a separate queue!\
- Web dashboard
# SETUP (on AlwaysData)
1. Import schema.sql
2. Connect via SSH and run:
```
git clone https://github.com/ShadowMilo/ShadowCore.git ~/ShadowCore
cd ~/ShadowCore
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
3. Configure database credentials and the IP salt in `/config`
4. Setup a Python WSGI website with the following:
- Application path: `/ShadowCore/app.py`
- Virtualenv directory: `/ShadowCore/venv`
- Working directory: `/ShadowCore`
5. Save and restart the site
6. Enjoy your shiny new GDPS!
# ROADMAP
- 1.0.0.0-b2-GD1.02: Rest of dashboard and `install.py` for easier installation
- 1.0.0.0-rc1-GD1.02: Secret...