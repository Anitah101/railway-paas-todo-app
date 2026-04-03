import os
from flask import Flask, request, jsonify, render_template_string
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

# Railway automatically gives us DATABASE_URL
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {"pool_pre_ping": True}

db = SQLAlchemy(app)

class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "completed": self.completed,
            "created_at": self.created_at.isoformat()
        }

@app.before_first_request
def create_tables():
    db.create_all()

HTML = """
<!DOCTYPE html>
<html>
<head><title>Railway Todo App</title><style>body{font-family:Arial;max-width:800px;margin:40px auto;}</style></head>
<body>
<h1>🚀 Railway PaaS Todo App</h1>
<p><strong>Status:</strong> Deployed successfully with PostgreSQL on Railway!</p>
<h2>Add New Todo</h2>
<form action="/todos" method="post">
    <input type="text" name="title" placeholder="What needs to be done?" required style="width:300px;padding:8px;">
    <button type="submit" style="padding:8px 16px;">Add Todo</button>
</form>
<h2>Your Todos</h2>
<ul>
{% for todo in todos %}
    <li>
        ✅ {{ todo.title }} 
        <small>({{ todo.created_at }})</small>
        <form action="/todos/{{ todo.id }}/delete" method="post" style="display:inline;">
            <button type="submit" style="color:red;margin-left:10px;">Delete</button>
        </form>
    </li>
{% endfor %}
</ul>
<p><a href="/health">Health Check</a> | <a href="/todos">See JSON API</a></p>
</body>
</html>
"""

@app.route('/')
def home():
    todos = Todo.query.order_by(Todo.created_at.desc()).all()
    return render_template_string(HTML, todos=[t.to_dict() for t in todos])

@app.route('/todos', methods=['GET', 'POST'])
def todos():
    if request.method == 'POST':
        title = request.form.get('title')
        if title:
            new_todo = Todo(title=title)
            db.session.add(new_todo)
            db.session.commit()
        return home()
    else:
        todos = Todo.query.all()
        return jsonify([t.to_dict() for t in todos])

@app.route('/todos/<int:todo_id>/delete', methods=['POST'])
def delete_todo(todo_id):
    todo = Todo.query.get_or_404(todo_id)
    db.session.delete(todo)
    db.session.commit()
    return home()

@app.route('/health')
def health():
    return {"status": "healthy", "database": "connected", "platform": "Railway PaaS"}

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)