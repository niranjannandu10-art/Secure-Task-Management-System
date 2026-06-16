from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt

app = Flask(__name__)

app.config['SECRET_KEY'] = 'SecureTaskManagerCapstone2026Key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(200))
    role = db.Column(db.String(20), default='user')

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    status = db.Column(db.String(50), default='Pending')
    user_id = db.Column(db.Integer)

@app.route('/')
def home():
    return redirect('/login')

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

        role = "user"

        if username.lower() == "admin":
            role = "admin"

        user = User(
            username=username,
            password=hashed_password,
            role=role
        )

        db.session.add(user)
        db.session.commit()

        return "User Registered Successfully"

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        

        if user and bcrypt.check_password_hash(user.password, password):


            session['user'] = username

            return redirect('/dashboard')


        return "Invalid Credentials"

    return render_template('login.html')

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():

    if 'user' not in session:
        return redirect('/login')

    current_user = User.query.filter_by(
        username=session['user']
    ).first()

    if request.method == 'POST':

        title = request.form['title']

        task = Task(
            title=title,
            user_id=current_user.id
        )

        db.session.add(task)
        db.session.commit()

    tasks = Task.query.filter_by(user_id=current_user.id).all()

    total_tasks = len(tasks)
    completed_tasks = len([t for t in tasks if t.status == "Completed"])
    pending_tasks = total_tasks - completed_tasks

    return render_template(
        'dashboard.html',
        tasks=tasks,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks
    )

@app.route('/edit/<int:task_id>', methods=['GET', 'POST'])
def edit_task(task_id):

    task = Task.query.get(task_id)

    if request.method == 'POST':

        task.title = request.form['title']

        db.session.commit()

        return redirect('/dashboard')

    return render_template(
        'edit_task.html',
        task=task
    )

@app.route('/delete/<int:task_id>')
def delete_task(task_id):

    task = Task.query.get(task_id)

    if task:

        db.session.delete(task)
        db.session.commit()

    return redirect('/dashboard')

@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect('/login')


@app.route('/admin')
def admin():

    if 'user' not in session:
        return redirect('/login')

    user = User.query.filter_by(
        username=session['user']
    ).first()

    if user.role != 'admin':
        return "Access Denied"

    users = User.query.all()
    tasks = Task.query.all()

    return render_template(
        'admin.html',
        users=users,
        tasks=tasks
    )

@app.route('/complete/<int:task_id>')
def complete_task(task_id):

    task = Task.query.get(task_id)

    if task:

        task.status = "Completed"

        db.session.commit()

    return redirect('/dashboard')

if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    app.run(host='0.0.0.0', port=5000, debug=False)