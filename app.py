from datetime import date, datetime, timedelta
from functools import wraps
from flask import Flask, render_template, redirect, url_for, flash, request, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import func
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message_category = "warning"

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(60), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="member", nullable=False)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Ingredient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    quantity = db.Column(db.Float, default=0, nullable=False)
    unit = db.Column(db.String(30), default="kg")
    quality = db.Column(db.String(30), default="Good")
    minimum_stock = db.Column(db.Float, default=0)
    expiry_date = db.Column(db.Date)
    notes = db.Column(db.Text)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Meal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    meal_date = db.Column(db.Date, nullable=False, index=True)
    meal_type = db.Column(db.String(20), nullable=False)
    menu = db.Column(db.String(255), nullable=False)
    planned_time = db.Column(db.String(30), default="")
    status = db.Column(db.String(30), default="Planned")
    notes = db.Column(db.Text)

class Assignment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    duty_date = db.Column(db.Date, nullable=False, index=True)
    meal_type = db.Column(db.String(20), default="All day")
    responsibility = db.Column(db.String(180), nullable=False)
    status = db.Column(db.String(30), default="Assigned")
    notes = db.Column(db.Text)
    member = db.relationship("User", backref="assignments")

class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    author_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    report_date = db.Column(db.Date, default=date.today, nullable=False)
    meal_type = db.Column(db.String(20), default="General")
    category = db.Column(db.String(50), default="General")
    title = db.Column(db.String(180), nullable=False)
    details = db.Column(db.Text, nullable=False)
    ingredient_name = db.Column(db.String(120))
    expected_quantity = db.Column(db.Float)
    available_quantity = db.Column(db.Float)
    quality = db.Column(db.String(30))
    priority = db.Column(db.String(20), default="Normal")
    status = db.Column(db.String(30), default="Pending")
    president_response = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    author = db.relationship("User", backref="reports")

class PurchaseRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    requester_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    ingredient_name = db.Column(db.String(120), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(30), default="kg")
    reason = db.Column(db.Text)
    status = db.Column(db.String(30), default="Pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    requester = db.relationship("User", backref="purchase_requests")

class Note(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    done = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

def week_of(raw):
    """Return (monday, [7 dates]) for the week containing `raw` (ISO date) or today."""
    try:
        d = date.fromisoformat(raw) if raw else date.today()
    except ValueError:
        d = date.today()
    start = d - timedelta(days=d.weekday())
    return start, [start + timedelta(days=i) for i in range(7)]

def read_date(raw, fallback=None):
    try:
        return date.fromisoformat(raw)
    except (TypeError, ValueError):
        return fallback or date.today()

def clean(text):
    return (text or "").strip() or None

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

def president_required(fn):
    @wraps(fn)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role != "president":
            abort(403)
        return fn(*args, **kwargs)
    return wrapped

@app.context_processor
def inject_globals():
    return {"today": date.today()}

@app.route("/")
@login_required
def dashboard():
    if current_user.role == "president":
        low_stock = Ingredient.query.filter(Ingredient.quantity <= Ingredient.minimum_stock).count()
        pending_reports = Report.query.filter_by(status="Pending").count()
        open_requests = PurchaseRequest.query.filter_by(status="Pending").count()
        meals = Meal.query.filter_by(meal_date=date.today()).order_by(Meal.meal_type).all()
        assignments = Assignment.query.filter_by(duty_date=date.today()).all()
        recent_reports = Report.query.order_by(Report.created_at.desc()).limit(5).all()
        return render_template("dashboard.html", low_stock=low_stock, pending_reports=pending_reports,
                               open_requests=open_requests, meals=meals, assignments=assignments,
                               recent_reports=recent_reports)
    assignments = Assignment.query.filter_by(member_id=current_user.id).order_by(Assignment.duty_date.desc()).limit(8).all()
    reports = Report.query.filter_by(author_id=current_user.id).order_by(Report.created_at.desc()).limit(5).all()
    return render_template("member_dashboard.html", assignments=assignments, reports=reports)

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        user = User.query.filter_by(username=request.form.get("username", "").strip()).first()
        if user and user.active and user.check_password(request.form.get("password", "")):
            login_user(user)
            flash(f"Welcome, {user.full_name}.", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))

@app.route("/members", methods=["GET", "POST"])
@president_required
def members():
    if request.method == "POST":
        username = request.form["username"].strip()
        if User.query.filter_by(username=username).first():
            flash("That username already exists.", "danger")
        else:
            user = User(full_name=request.form["full_name"].strip(), username=username,
                        role="member", active=True)
            user.set_password(request.form["password"])
            db.session.add(user)
            db.session.commit()
            flash("Member account created.", "success")
        return redirect(url_for("members"))
    return render_template("members.html", members=User.query.filter_by(role="member").order_by(User.full_name).all())

@app.route("/members/<int:user_id>/toggle", methods=["POST"])
@president_required
def toggle_member(user_id):
    user = db.get_or_404(User, user_id)
    if user.role == "president":
        abort(403)
    user.active = not user.active
    db.session.commit()
    flash("Member account status updated.", "success")
    return redirect(url_for("members"))

@app.route("/ingredients", methods=["GET", "POST"])
@login_required
def ingredients():
    if request.method == "POST":
        if current_user.role != "president":
            abort(403)
        name = request.form["name"].strip()
        item = Ingredient.query.filter(func.lower(Ingredient.name) == name.lower()).first()
        if item:
            item.quantity += float(request.form["quantity"])
            item.unit = request.form["unit"]
            item.quality = request.form["quality"]
            item.minimum_stock = float(request.form.get("minimum_stock") or 0)
            item.expiry_date = date.fromisoformat(request.form["expiry_date"]) if request.form.get("expiry_date") else None
            item.notes = clean(request.form.get("notes")) or item.notes
        else:
            item = Ingredient(name=name, quantity=float(request.form["quantity"]), unit=request.form["unit"],
                              quality=request.form["quality"], minimum_stock=float(request.form.get("minimum_stock") or 0),
                              expiry_date=date.fromisoformat(request.form["expiry_date"]) if request.form.get("expiry_date") else None,
                              notes=request.form.get("notes"))
            db.session.add(item)
        db.session.commit()
        flash("Ingredient saved. Quantity is added to existing stock when the ingredient already exists.", "success")
        return redirect(url_for("ingredients"))
    return render_template("ingredients.html", ingredients=Ingredient.query.order_by(Ingredient.name).all())

@app.route("/ingredients/<int:item_id>/adjust", methods=["POST"])
@president_required
def adjust_ingredient(item_id):
    item = db.get_or_404(Ingredient, item_id)
    amount = float(request.form["amount"])
    if item.quantity + amount < 0:
        flash("Stock cannot become negative.", "danger")
    else:
        item.quantity += amount
        db.session.commit()
        flash("Stock adjusted.", "success")
    return redirect(url_for("ingredients"))

@app.route("/meals", methods=["GET", "POST"])
@login_required
def meals():
    if request.method == "POST":
        if current_user.role != "president":
            abort(403)
        meal = Meal(meal_date=read_date(request.form.get("meal_date")),
                    meal_type=request.form.get("meal_type", "Lunch"), menu=request.form["menu"].strip(),
                    planned_time=request.form.get("planned_time", ""),
                    status=request.form.get("status", "Planned"), notes=clean(request.form.get("notes")))
        db.session.add(meal)
        db.session.commit()
        flash("Meal added.", "success")
        return redirect(url_for("meals", week=meal.meal_date.isoformat()))
    start, days = week_of(request.args.get("week"))
    grid = {}
    for m in Meal.query.filter(Meal.meal_date.between(days[0], days[-1])).order_by(Meal.id).all():
        grid.setdefault(f"{m.meal_date.isoformat()}|{m.meal_type}", []).append(m)
    return render_template("meals.html", days=days, grid=grid, week_start=start,
                           prev_week=(start - timedelta(days=7)).isoformat(),
                           next_week=(start + timedelta(days=7)).isoformat(),
                           is_this_week=(start == week_of(None)[0]))

@app.route("/meals/<int:meal_id>/edit", methods=["POST"])
@president_required
def meal_edit(meal_id):
    meal = db.get_or_404(Meal, meal_id)
    meal.meal_date = read_date(request.form.get("meal_date"), meal.meal_date)
    meal.meal_type = request.form.get("meal_type", meal.meal_type)
    meal.menu = request.form["menu"].strip()
    meal.status = request.form.get("status", meal.status)
    meal.notes = clean(request.form.get("notes"))
    db.session.commit()
    flash("Meal updated.", "success")
    return redirect(url_for("meals", week=meal.meal_date.isoformat()))

@app.route("/meals/<int:meal_id>/delete", methods=["POST"])
@president_required
def meal_delete(meal_id):
    meal = db.get_or_404(Meal, meal_id)
    week = meal.meal_date.isoformat()
    db.session.delete(meal)
    db.session.commit()
    flash("Meal removed.", "success")
    return redirect(url_for("meals", week=week))

@app.route("/meals/<int:meal_id>/status", methods=["POST"])
@president_required
def meal_status(meal_id):
    meal = db.get_or_404(Meal, meal_id)
    meal.status = request.form["status"]
    db.session.commit()
    flash("Meal status updated.", "success")
    return redirect(url_for("meals"))

@app.route("/assignments", methods=["GET", "POST"])
@login_required
def assignments():
    if request.method == "POST":
        if current_user.role != "president":
            abort(403)
        assignment = Assignment(member_id=int(request.form["member_id"]),
                                duty_date=read_date(request.form.get("duty_date")),
                                meal_type=request.form.get("meal_type", "All day"),
                                responsibility=request.form["responsibility"].strip(),
                                notes=clean(request.form.get("notes")))
        db.session.add(assignment)
        db.session.commit()
        flash("Duty assigned.", "success")
        return redirect(url_for("assignments", week=assignment.duty_date.isoformat()))
    start, days = week_of(request.args.get("week"))
    query = Assignment.query.filter(Assignment.duty_date.between(days[0], days[-1]))
    if current_user.role != "president":
        query = query.filter_by(member_id=current_user.id)
    items = query.order_by(Assignment.id).all()
    grid = {}
    for a in items:
        grid.setdefault(f"{a.member_id}|{a.duty_date.isoformat()}", []).append(a)
    active_members = User.query.filter_by(role="member", active=True).order_by(User.full_name).all()
    if current_user.role == "president":
        busy = {a.member_id for a in items}
        rows = [u for u in User.query.filter_by(role="member").order_by(User.full_name).all() if u.active or u.id in busy]
    else:
        rows = [current_user]
    return render_template("assignments.html", days=days, grid=grid, rows=rows, active_members=active_members,
                           week_start=start, prev_week=(start - timedelta(days=7)).isoformat(),
                           next_week=(start + timedelta(days=7)).isoformat(),
                           is_this_week=(start == week_of(None)[0]))

@app.route("/assignments/<int:assignment_id>/edit", methods=["POST"])
@president_required
def assignment_edit(assignment_id):
    a = db.get_or_404(Assignment, assignment_id)
    a.member_id = int(request.form.get("member_id", a.member_id))
    a.duty_date = read_date(request.form.get("duty_date"), a.duty_date)
    a.meal_type = request.form.get("meal_type", a.meal_type)
    a.responsibility = request.form["responsibility"].strip()
    a.notes = clean(request.form.get("notes"))
    if request.form.get("status") in ("Assigned", "Completed"):
        a.status = request.form["status"]
    db.session.commit()
    flash("Duty updated.", "success")
    return redirect(url_for("assignments", week=a.duty_date.isoformat()))

@app.route("/assignments/<int:assignment_id>/delete", methods=["POST"])
@president_required
def assignment_delete(assignment_id):
    a = db.get_or_404(Assignment, assignment_id)
    week = a.duty_date.isoformat()
    db.session.delete(a)
    db.session.commit()
    flash("Duty removed.", "success")
    return redirect(url_for("assignments", week=week))

@app.route("/assignments/<int:assignment_id>/complete", methods=["POST"])
@login_required
def complete_assignment(assignment_id):
    assignment = db.get_or_404(Assignment, assignment_id)
    if current_user.role != "president" and assignment.member_id != current_user.id:
        abort(403)
    assignment.status = "Completed"
    db.session.commit()
    flash("Duty marked as completed.", "success")
    return redirect(url_for("assignments", week=assignment.duty_date.isoformat()))

@app.route("/reports", methods=["GET", "POST"])
@login_required
def reports():
    if request.method == "POST":
        report = Report(author_id=current_user.id,
                        report_date=read_date(request.form.get("report_date")),
                        meal_type=request.form.get("meal_type", "General"),
                        category=request.form.get("category", "General"),
                        title=request.form["title"].strip(), details=request.form["details"].strip(),
                        ingredient_name=clean(request.form.get("ingredient_name")),
                        expected_quantity=float(request.form["expected_quantity"]) if request.form.get("expected_quantity") else None,
                        available_quantity=float(request.form["available_quantity"]) if request.form.get("available_quantity") else None,
                        quality=request.form.get("quality") or None, priority=request.form.get("priority", "Normal"))
        db.session.add(report)
        db.session.commit()
        flash("Report sent to the Food Sector President.", "success")
        return redirect(url_for("reports"))
    president = current_user.role == "president"
    report_q, request_q = Report.query, PurchaseRequest.query
    if not president:
        report_q = report_q.filter_by(author_id=current_user.id)
        request_q = request_q.filter_by(requester_id=current_user.id)
    notes = Note.query.order_by(Note.done, Note.created_at.desc()).all() if president else []
    tab = "requests" if request.args.get("tab") == "requests" else "reports"
    return render_template("reports.html", reports=report_q.order_by(Report.created_at.desc()).all(),
                           requests=request_q.order_by(PurchaseRequest.created_at.desc()).all(),
                           notes=notes, tab=tab)

@app.route("/reports/<int:report_id>/review", methods=["POST"])
@president_required
def review_report(report_id):
    report = db.get_or_404(Report, report_id)
    report.status = request.form["status"]
    report.president_response = request.form.get("response", "").strip()
    db.session.commit()
    flash("Report review saved.", "success")
    return redirect(url_for("reports"))

@app.route("/requests", methods=["GET", "POST"])
@login_required
def purchase_requests():
    if request.method == "POST":
        req = PurchaseRequest(requester_id=current_user.id,
                              ingredient_name=request.form["ingredient_name"].strip(),
                              quantity=float(request.form["quantity"]), unit=request.form["unit"],
                              reason=clean(request.form.get("reason")))
        db.session.add(req)
        db.session.commit()
        flash("Supply request sent.", "success")
    return redirect(url_for("reports", tab="requests"))

@app.route("/requests/<int:req_id>/status", methods=["POST"])
@president_required
def request_status(req_id):
    req = db.get_or_404(PurchaseRequest, req_id)
    req.status = request.form["status"]
    db.session.commit()
    flash("Request status updated.", "success")
    return redirect(url_for("reports", tab="requests"))

@app.route("/notes", methods=["POST"])
@president_required
def add_note():
    text = clean(request.form.get("content"))
    if text:
        db.session.add(Note(content=text))
        db.session.commit()
    return redirect(url_for("reports"))

@app.route("/notes/<int:note_id>/toggle", methods=["POST"])
@president_required
def toggle_note(note_id):
    note = db.get_or_404(Note, note_id)
    note.done = not note.done
    db.session.commit()
    return redirect(url_for("reports"))

@app.route("/notes/<int:note_id>/delete", methods=["POST"])
@president_required
def delete_note(note_id):
    db.session.delete(db.get_or_404(Note, note_id))
    db.session.commit()
    return redirect(url_for("reports"))

@app.route("/reports/export")
@president_required
def export_reports():
    import csv, io
    from flask import make_response
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Member", "Meal", "Category", "Title", "Details", "Priority", "Status"])
    for r in Report.query.order_by(Report.report_date.desc()).all():
        writer.writerow([r.report_date, r.author.full_name, r.meal_type, r.category, r.title,
                         r.details, r.priority, r.status])
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=food_sector_reports.csv"
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    return response

@app.errorhandler(403)
def forbidden(error):
    return render_template("error.html", code=403, message="You do not have permission to access this page."), 403

@app.errorhandler(404)
def not_found(error):
    return render_template("error.html", code=404, message="The requested page could not be found."), 404

def initialize_database():
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username="admin").first():
            admin = User(full_name="Food Sector President", username="admin", role="president")
            admin.set_password("Admin@123")
            db.session.add(admin)
            db.session.commit()
            print("Initial president account created: admin / Admin@123")

if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)
