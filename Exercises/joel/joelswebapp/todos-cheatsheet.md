# Todos Cheatsheet — adding todo functionality to joelswebapp

A step-by-step guide. Each section is one functionality — build them in order,
top to bottom. Nothing here is applied to the webapp; copy each piece in
yourself as you go.

Storage: a **JSON file** (`todos.json`). SQLite can replace it later — only
Step 0 and the tiny helpers would change; the routes and templates stay the same.

---

## What's new compared to the current app

The app today (`app.py`) only returns strings from URLs. Todos need three new
ideas:

| New idea | What it is | Why we need it |
|---|---|---|
| Templates | HTML files in a `templates/` folder, rendered with Jinja2 | A todo app needs forms and lists, not plain strings |
| Forms + POST | `<form method="POST">` in HTML, `request.form` in Flask | "Add todo" and "Update todo" send data to the server |
| Storage | Read/write `todos.json` | Todos must survive between requests |

Flask is installed with Jinja2 already — nothing new to `pip install`.

New folder layout when you're done:

```
joelswebapp/
├── app.py
├── todos.json          # created automatically on first save
└── templates/
    ├── base.html
    ├── todo_form.html
    ├── todo_list.html
    └── todo_detail.html
```

Routes you will end up with:

| Route | Method | What it does | Cheatsheet step |
|---|---|---|---|
| `/todo/new` | GET | Show the "add a todo" form | Step 1 |
| `/todo` | POST | Save the submitted todo | Step 1 |
| `/todos` | GET | List all todos | Step 2 |
| `/todo/<int:todo_id>` | GET | Show one todo | Step 3 |
| `/todo/<int:todo_id>/update` | GET | Show prefilled edit form | Step 4 |
| `/todo/<int:todo_id>/update` | POST | Save the edited todo | Step 4 |

---

## Step 0 — Storage helpers (the JSON "database")

Add at the top of `app.py`. Every later step uses these three helpers, so they
come first.

```python
import json
import os

from flask import Flask, redirect, request, render_template, url_for

app = Flask(__name__)

TODO_FILE = "todos.json"


def load_todos():
    """Read todos.json and return a list of todo dicts. Empty list if missing."""
    if not os.path.exists(TODO_FILE):
        return []
    with open(TODO_FILE, "r") as f:
        return json.load(f)


def save_todos(todos):
    """Write the whole list back to todos.json."""
    with open(TODO_FILE, "w") as f:
        json.dump(todos, f, indent=2)


def next_id(todos):
    """Ids are 1, 2, 3, ... — always one more than the highest existing id."""
    if not todos:
        return 1
    return max(todo["id"] for todo in todos) + 1
```

Notes:

- `load_todos()` handles the very first run, when the file doesn't exist yet.
- `json.dump(..., indent=2)` keeps the file human-readable — open it in an
  editor to see your todos, which is great while learning.
- A todo looks like: `{"id": 1, "task": "buy milk", "done": false}`.

---

## Step 1 — Add a new todo (UI + save)

**Functionality #1: a UI that lets me add a new todo.**

Two routes work together — one shows the form (GET), one receives the submit
(POST):

```python
@app.route("/todo/new")
def new_todo():
    """Show the empty form."""
    return render_template("todo_form.html", todo=None)


@app.route("/todo", methods=["POST"])
def create_todo():
    """Receive the form submit and save the todo."""
    task = request.form["task"]          # read what the user typed
    todos = load_todos()
    todos.append({"id": next_id(todos), "task": task, "done": False})
    save_todos(todos)
    return redirect(url_for("list_todos"))   # go to the list after saving
```

The template `templates/todo_form.html`:

```html
{% extends "base.html" %}

{% block content %}
  <h1>Add a new todo</h1>
  <!-- action = where the form is sent, method = how -->
  <form action="{{ url_for('create_todo') }}" method="POST">
    <label for="task">Todo:</label>
    <input type="text" id="task" name="task" required>
    <button type="submit">Add</button>
  </form>
{% endblock %}
```

Key ideas:

- `name="task"` on the input is what `request.form["task"]` reads — the HTML
  `name` and the Python key must match.
- `methods=["POST"]` on the route — without it Flask answers **405 Method Not
  Allowed** because POST is not allowed by default.
- `redirect(...)` after saving means refreshing the page won't submit the todo
  twice (the refresh repeats the redirect's GET, not the POST).

---

## Step 2 — List all todos (the button)

**Functionality #2: a button to list all todos.**

One route:

```python
@app.route("/todos")
def list_todos():
    todos = load_todos()
    return render_template("todo_list.html", todos=todos)
```

The template `templates/todo_list.html`:

```html
{% extends "base.html" %}

{% block content %}
  <h1>All todos</h1>

  {% if todos %}
    <ul>
      {% for todo in todos %}
        <li>
          {# each row links to that todo's own page (Step 3) #}
          <a href="{{ url_for('show_todo', todo_id=todo['id']) }}">
            {{ todo["id"] }} — {{ todo["task"] }}
          </a>
        </li>
      {% endfor %}
    </ul>
  {% else %}
    <p>No todos yet. <a href="{{ url_for('new_todo') }}">Add one</a>.</p>
  {% endif %}
{% endblock %}
```

The button itself lives in the shared layout `templates/base.html`, so it's on
every page:

```html
<!DOCTYPE html>
<html>
<head>
  <title>joelswebapp</title>
</head>
<body>
  <nav>
    <!-- the two buttons for the whole app -->
    <a href="{{ url_for('new_todo') }}"><button>Add a todo</button></a>
    <a href="{{ url_for('list_todos') }}"><button>List all todos</button></a>
  </nav>
  <hr>
  {% block content %}{% endblock %}
</body>
</html>
```

Key ideas:

- `base.html` + `{% extends %}` = shared layout; each page only fills in the
  `{% block content %}`.
- `{% for %}` / `{% if %}` are Jinja2 — same idea as Python, but inside `{% %}`.
- `url_for('list_todos')` builds `/todos` from the function's name. Prefer it
  over hardcoding paths: rename the URL later and every link keeps working.

---

## Step 3 — Query for one todo

**Functionality #3: if I query for the todo, I can see it.**

Querying = visiting `/todo/5`. It uses a variable rule, exactly like the
existing `/<name>` route in the app — just with `int` so the id is a number:

```python
@app.route("/todo/<int:todo_id>")
def show_todo(todo_id):
    todos = load_todos()
    todo = next((t for t in todos if t["id"] == todo_id), None)
    if todo is None:
        return f"No todo with id {todo_id}", 404
    return render_template("todo_detail.html", todo=todo)
```

The template `templates/todo_detail.html`:

```html
{% extends "base.html" %}

{% block content %}
  <h1>Todo #{{ todo["id"] }}</h1>
  <p>{{ todo["task"] }}</p>
  <p>Done? {{ "yes" if todo["done"] else "not yet" }}</p>

  <!-- the edit button (Step 4) -->
  <a href="{{ url_for('update_todo', todo_id=todo['id']) }}">
    <button>Edit this todo</button>
  </a>
{% endblock %}
```

Key ideas:

- `next((t for t in ...), None)` searches the list; `None` means "not found".
- Returning a second value (`404`) sets the HTTP status — the browser shows the
  message, and the status code says "not found".

---

## Step 4 — Update a todo at `/todo/<id>/update`

**Functionality #4: `/todo/5/update` shows a UI that lets me update todo 5.**

One route, two methods. Same URL, two behaviours — this is the pattern to
remember:

```python
@app.route("/todo/<int:todo_id>/update", methods=["GET", "POST"])
def update_todo(todo_id):
    todos = load_todos()
    todo = next((t for t in todos if t["id"] == todo_id), None)
    if todo is None:
        return f"No todo with id {todo_id}", 404

    if request.method == "POST":
        # the form was submitted from this same URL — save the change
        todo["task"] = request.form["task"]
        save_todos(todos)
        return redirect(url_for("show_todo", todo_id=todo_id))

    # request.method == "GET" — show the form, prefilled with the current task
    return render_template("todo_form.html", todo=todo)
```

The same `todo_form.html` from Step 1 is reused — that's why Step 1 passed
`todo=None`. With a todo present, the form prefills and changes its title:

```html
{% extends "base.html" %}

{% block content %}
  {% if todo %}
    <h1>Update todo #{{ todo["id"] }}</h1>
  {% else %}
    <h1>Add a new todo</h1>
  {% endif %}

  <!-- value= prefills the box when editing; empty when adding -->
  <form action="{{ url_for('create_todo' if not todo else 'update_todo',
                           todo_id=todo['id'] if todo else None) }}"
        method="POST">
    <label for="task">Todo:</label>
    <input type="text" id="task" name="task"
           value="{{ todo['task'] if todo else '' }}" required>
    <button type="submit">{{ "Save changes" if todo else "Add" }}</button>
  </form>
{% endblock %}
```

*(If the two-branch `url_for` feels dense, make a separate `todo_edit.html` —
clarity beats cleverness while learning.)*

Key ideas:

- **GET vs POST on one URL**: GET = "show me the edit page", POST = "here are
  my changes". This is how real web apps structure edit screens.
- `todo["task"] = ...` mutates the dict found in the list; then the whole list
  is saved back to the file.
- After a successful POST, redirect to the todo's page — refresh-safe and the
  user sees the saved result.

---

## Extras (same patterns, once Steps 1–4 feel natural)

**Mark done / not done** — POST to a toggle route, then redirect back:

```python
@app.route("/todo/<int:todo_id>/toggle", methods=["POST"])
def toggle_todo(todo_id):
    todos = load_todos()
    todo = next((t for t in todos if t["id"] == todo_id), None)
    if todo:
        todo["done"] = not todo["done"]
        save_todos(todos)
    return redirect(url_for("list_todos"))
```

**Delete** — same shape as toggle: find, `todos.remove(todo)`, save, redirect.

---

## Run it

```bash
# inside joelswebapp/, with the venv active — same as getting-started.md
flask run --port 8888
```

Then, in the browser or with curl:

```bash
curl http://127.0.0.1:8888/todo/new        # the add form
curl -X POST http://127.0.0.1:8888/todo -d "task=buy milk"   # add one
curl http://127.0.0.1:8888/todos          # list all
curl http://127.0.0.1:8888/todo/1         # query todo 1
curl http://127.0.0.1:8888/todo/1/update  # the edit form for todo 1
```

## Common errors, quick fixes

| Error | Cause | Fix |
|---|---|---|
| `405 Method Not Allowed` | Route lacks `methods=["POST"]` | Add it to the decorator |
| `TemplateNotFound` | Template file outside `templates/` | Flask only looks in a `templates/` folder next to `app.py` |
| `400 Bad Request` / KeyError | `request.form["task"]` but the input's `name` differs | HTML `name=` must match the Python key |
| Todo added twice on refresh | Rendered a page straight from the POST route | `return redirect(url_for(...))` after saving |
| Changes don't appear | Wrong cwd when running flask | Run `flask run` from inside `joelswebapp/` so `todos.json` lands there |
