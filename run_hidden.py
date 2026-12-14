# Starts the Food Sector app without debug mode or the auto-reloader (quiet, one process).
from app import app, initialize_database

initialize_database()
app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
