from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///expenses.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ---------------- MODELS ---------------- #

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    expenses = db.relationship('Expense', backref='user', lazy=True)

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, default=datetime.utcnow)
    description = db.Column(db.String(255))

# ---------------- ROUTES ---------------- #

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('homepage.html')

# ---------- AUTHENTICATION ---------- #
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        existing = User.query.filter_by(username=username).first()
        if existing:
            flash('Username already exists!', 'danger')
            return redirect(url_for('signup'))
        user = User(username=username, password=password)
        db.session.add(user)
        db.session.commit()
        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['user_id'] = user.id
            flash('Welcome back!', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid credentials!', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))

# ---------- DASHBOARD ---------- #
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    expenses = Expense.query.filter_by(user_id=user_id).order_by(Expense.date.desc()).all()
    total = sum(e.amount for e in expenses)
    categories = {}
    for e in expenses:
        categories[e.category] = categories.get(e.category, 0) + e.amount
    return render_template('home.html', expenses=expenses, total=total, categories=categories)

# ---------- ADD EXPENSE ---------- #
@app.route('/add', methods=['GET', 'POST'])
def add_expense():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        expense = Expense(
            user_id=session['user_id'],
            category=request.form['category'],
            amount=float(request.form['amount']),
            date=datetime.strptime(request.form['date'], '%Y-%m-%d'),
            description=request.form['description']
        )
        db.session.add(expense)
        db.session.commit()
        flash('Expense added successfully!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('add.html')

# ---------- EDIT EXPENSE ---------- #
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_expense(id):
    expense = Expense.query.get_or_404(id)
    if request.method == 'POST':
        expense.category = request.form['category']
        expense.amount = float(request.form['amount'])
        expense.date = datetime.strptime(request.form['date'], '%Y-%m-%d')
        expense.description = request.form['description']
        db.session.commit()
        flash('Expense updated successfully!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('edit.html', expense=expense)

# ---------- DELETE EXPENSE ---------- #
@app.route('/delete/<int:id>')
def delete_expense(id):
    expense = Expense.query.get_or_404(id)
    db.session.delete(expense)
    db.session.commit()
    flash('Expense deleted.', 'info')
    return redirect(url_for('dashboard'))

# ---------- FILTER BY TIME ---------- #
@app.route('/month')
def month_view():
    user_id = session['user_id']
    now = datetime.now()
    expenses = Expense.query.filter(
        Expense.user_id == user_id,
        db.extract('month', Expense.date) == now.month
    ).all()
    total = sum(e.amount for e in expenses)
    return render_template('month.html', expenses=expenses, total=total)

@app.route('/year')
def year_view():
    user_id = session['user_id']
    now = datetime.now()
    expenses = Expense.query.filter(
        Expense.user_id == user_id,
        db.extract('year', Expense.date) == now.year
    ).all()
    total = sum(e.amount for e in expenses)
    return render_template('year.html', expenses=expenses, total=total)

# ---------- INIT ---------- #
if __name__ == '__main__':
    if not os.path.exists('expenses.db'):
        db.create_all()
    app.run(debug=True)

@app.route('/year')
def year_view():
    user_id = session['user_id']
    now = datetime.now()
    expenses = Expense.query.filter(
        Expense.user_id == user_id,
        db.extract('year', Expense.date) == now.year
    ).all()

    # Prepare monthly totals
    monthly_data = {}
    for e in expenses:
        month = e.date.strftime('%B')
        monthly_data[month] = monthly_data.get(month, 0) + e.amount
    year_total = sum(e.amount for e in expenses)

    return render_template('year.html', monthly_data=monthly_data, year_total=year_total)
