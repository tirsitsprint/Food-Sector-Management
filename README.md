# AASTU Food Sector Management System

Software Requirements Specification, version 1.1 (updated 14 December 2026)

Prepared for the AASTU Student Union, Food Sector

## 1. Purpose

This document describes what the Food Sector Management System does and what it is still expected to do. The system replaces scattered manual records and chat messages with one organised place where the Food Sector President manages supplies, meal schedules and monitoring duties, and where union members report what they observe.

This version updates the original project description to match the current build. Section 9 lists the original requirements that are not built yet.

## 2. Scope

The system is a web application that runs on the president's computer (Flask and SQLite) and is opened in a browser. It works without an internet connection. A desktop version, started from a desktop icon, is planned.

It covers four areas: ingredient inventory, the weekly meal schedule, the weekly duty schedule, and reporting (including supply requests). It does not handle payments, student meal records or notifications.

## 3. Users and permissions

### 3.1 Food Sector President (administrator)

The president has full control. The president can:

- Create union member accounts and enable or disable them.
- Register incoming ingredients, and adjust stock up or down.
- Add, edit and delete meals in the weekly meal schedule.
- Assign, edit and delete monitoring duties in the weekly duty schedule.
- Review reports, respond to them and change their status.
- Approve, reject or mark supply requests as purchased.
- Export all reports to a CSV file.
- Keep private sticky notes.

### 3.2 Union member

A member has a personal account created by the president. A member can:

- View the ingredient list (read only).
- View the meal schedule and open any meal to see its details.
- View their own assigned duties and mark them complete.
- Submit reports and supply requests, and track their status.

Members cannot see other members' duties, the sticky notes, or the member list. Every restricted action is also blocked on the server, so a member who types a restricted address receives a permission error.

## 4. Functional requirements

### 4.1 Sign in and accounts

- FR-1. Users sign in with a username and password. Passwords are stored hashed.
- FR-2. On first run the system creates the president account (username admin). The default password must be changed before real use.
- FR-3. The president can create a member account with a full name, username and temporary password (at least 8 characters).
- FR-4. The president can disable a member, who can then no longer sign in, and enable them again. Disabling asks for confirmation.

### 4.2 Ingredients and inventory

- FR-5. The president registers stock with ingredient name, quantity, unit (kg, litre, piece, bag, box), quality (Good, Acceptable, Poor), a low-stock level and an optional expiry date.
- FR-6. If the ingredient already exists, the entered quantity is added to its current stock.
- FR-7. The president can adjust stock with a positive or negative amount. Stock cannot become negative.
- FR-8. An ingredient is marked Low when its quantity is at or below its low-stock level, and Expired when its expiry date has passed.
- FR-9. The list can be searched and filtered by Low stock and Expired.

### 4.3 Meal schedule

- FR-10. The schedule is shown as a weekly table. The rows are Breakfast, Lunch and Dinner. The columns are the days of the week, Monday to Sunday.
- FR-11. Each cell shows the menu and a colour-coded status: Planned, In preparation, Completed or Delayed.
- FR-12. Clicking a meal opens its details: date, meal, menu, status and description.
- FR-13. The president can add a meal by clicking an empty cell, edit a meal (date, meal, menu, status, description) and delete it.
- FR-14. Users move between weeks with previous and next buttons, and can jump back to the current week. Today's column is highlighted.

### 4.4 Duty assignments

- FR-15. Duties are shown as a weekly table. The rows are members and the columns are days.
- FR-16. A cell shows each duty for that member on that day (a member can have several). Colour shows whether the duty is Assigned or Completed.
- FR-17. Clicking a duty opens its details: member, date, meal, duty, status and description.
- FR-18. The president can assign a duty by clicking a cell, edit any duty (including its status and member) and delete it.
- FR-19. A member sees only their own row and can mark their own duties complete. The president can also mark any duty complete.
- FR-20. Week navigation works the same way as in the meal schedule, so earlier weeks serve as the assignment history.

### 4.5 Reports and supply requests

Reports and supply requests share one page, in two tabs. The president sees sticky notes beside them.

- FR-21. Any user can submit a report with a title, category (Ingredient quality, Shortage, Preparation, Distribution, Hygiene and safety, General), priority (Normal, High, Urgent) and details. Ingredient name, quality, expected quantity and available quantity are optional.
- FR-22. A report has a status: Pending, Under review, Resolved or Rejected. The president sets the status and may write a response, which the member can read.
- FR-23. Members see only their own reports. The president sees all reports and can export them to CSV.
- FR-24. Any user can submit a supply request with ingredient, quantity, unit and an optional reason.
- FR-25. A request has a status: Pending, Approved, Rejected or Purchased. Only the president changes it, and the change saves immediately.
- FR-26. Both lists can be searched and filtered by status.

### 4.6 Sticky notes (president only)

- FR-27. The president can write a short note, mark it done or reopen it, and delete it.
- FR-28. The notes panel occupies the right third of the Reports and requests page. Open notes appear before finished ones.

### 4.7 Dashboards

- FR-29. The president's dashboard shows four counts that link to their pages: meals planned today (of three), low-stock ingredients, reports waiting for review, and supply requests waiting for a decision. It also shows today's three meal slots, today's duty team, and the most recent reports, with quick actions to add a meal, assign a duty and add stock.
- FR-30. A member's dashboard shows today's duties first, then other recent duties, their recent reports, and quick actions to write a report or request supplies.

## 5. Interface requirements

- UI-1. A left sidebar gives access to Dashboard, Ingredients, Meal programs, Assignments, Reports and requests, and (for the president) Members. On small screens it becomes a slide-out menu.
- UI-2. The system offers a light theme and a black theme. A switch button is on every screen, and the choice is remembered in that browser.
- UI-3. Adding and editing happens in small pop-up dialogs, so list pages stay uncluttered. Forms ask only for relevant information, and optional fields are marked.
- UI-4. Status colours are consistent: green for done or good, amber for needing attention, red for a problem, blue for planned or in progress.
- UI-5. Confirmation and error messages appear as short notifications that fade away.
- UI-6. Empty pages explain what to do next and offer the relevant button.
- UI-7. The interface must work on a phone-sized screen and must be usable with the keyboard.

## 6. Data requirements

The system stores the following records in a SQLite database file (food_sector.db).

- User: full name, username, hashed password, role (president or member), active flag.
- Ingredient: name, quantity, unit, quality, low-stock level, expiry date, notes.
- Meal: date, meal type, menu, status, description, planned time.
- Assignment: member, date, meal, duty, status, description.
- Report: author, date, category, priority, title, details, optional ingredient fields, status, president's response.
- Purchase request: requester, ingredient, quantity, unit, reason, status, date.
- Note: text, done flag, date.

## 7. Main workflow

1. The president registers incoming ingredients with quantity and quality.
2. The president fills in the week's meals in the meal schedule.
3. The president assigns members to days and responsibilities in the duty schedule.
4. Members open their duties, inspect ingredients and watch preparation and distribution.
5. Members send reports and supply requests.
6. The president reviews reports, writes a response, and approves or rejects requests.
7. The president uses sticky notes to track their own follow-ups.
8. Past weeks, reports and requests stay stored as the historical record.

## 8. Non-functional requirements

- NFR-1. Technology: Python 3.10 or newer, Flask, Flask-SQLAlchemy, Flask-Login and SQLite.
- NFR-2. The application runs fully offline. All styles, icons and scripts are bundled, with no external services.
- NFR-3. Permissions are enforced on the server, not only hidden in the interface.
- NFR-4. For real deployment the secret key must be set, debug mode turned off, and the default president password changed.
- NFR-5. The database file must be backed up regularly by copying it.
- NFR-6. Pages should load in under two seconds on an ordinary computer with a normal week of data.

## 9. Not yet built

These items from the original project description are not in the current version:

- Required ingredients for each meal, and automatic stock deduction when a meal is completed.
- Consumption records and a separate damaged-product record.
- Records of unexpected menu changes.
- Weekly and monthly operational summaries, and charts.
- Member profile pages.
- A password-change screen and a password-reset process.
- Email or SMS notifications.
- A packaged desktop application (.exe). For now the app is started from a desktop shortcut that opens it in the browser.

## 10. Expected outcome

The president gets a clear picture of food operations in one place: what is in stock, what is cooking this week, who is on duty, and what problems are open. Members can take part in monitoring without needing the president's attention for every step. Together this improves coordination, accountability, transparency and the organisation of food service at AASTU.
