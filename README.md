# AASTU Food Sector Management System

A Flask + SQLite web application for managing the AASTU Student Union Food Sector.

## Features
- Role-based access: Food Sector President and union members
- Ingredient inventory, quality levels, low-stock indicators, and stock adjustments
- Breakfast, lunch, and dinner program scheduling and status tracking
- Daily member duty assignments and completion tracking
- Monitoring reports with shortage quantities, quality observations, priority, review, and resolution
- Purchase/replenishment requests and approval status
- CSV export of monitoring reports
- Weekly meal and duty schedules as clickable tables (president adds/edits/deletes; members view)
- Reports and supply requests on one page, with sticky notes for the president
- Light and black themes (switch button, remembered per browser)
- Clean sidebar interface with pop-up forms, search and filters (no external libraries)

## Requirements
- Python 3.10 or newer
- No internet needed: styles, icons and scripts are all bundled

## Run on Windows PowerShell

```powershell
# 1. Extract the ZIP and enter the project folder
cd AASTU_Food_Sector_System

# 2. Create a virtual environment
py -m venv venv

# 3. Activate it
.\venv\Scripts\Activate.ps1

# If PowerShell blocks activation, run this once in the current terminal:
# Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

# 4. Install dependencies
python -m pip install -r requirements.txt

# 5. Start the application
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## First login

The first run automatically creates the president account:

- Username: `admin`
- Password: `Admin@123`

Change the default password before using the system with real information. For a real deployment, set a strong `SECRET_KEY`, use HTTPS, disable debug mode, and add a password-change workflow.

## First setup workflow
1. Sign in as the president.
2. Open **Members** and create accounts for union members.
3. Add incoming supplies under **Ingredients** and set minimum stock levels.
4. Create the daily meal programs under **Meal programs**.
5. Assign members and monitoring responsibilities under **Assignments**.
6. Members sign in, complete their duties, submit reports, and create supply requests.
7. The president reviews reports and updates request statuses.

## Data storage
The SQLite database file `food_sector.db` is created automatically in the project folder when the application starts. Keep a backup of this file.

## Project structure
```
app.py            routes and database models
config.py         settings
static/style.css  all styling (light and dark colors are variables at the top)
static/app.js     dialogs, search/filters, notifications
templates/        one HTML file per page; _ui.html holds shared icons and badges
```

## Notes
- This is a functional MVP intended for local testing and further development.
- The current version tracks inventory quantities and adjustments, but does not yet automatically deduct recipe quantities when meals are marked completed.
- There is no email/SMS notification integration yet.
