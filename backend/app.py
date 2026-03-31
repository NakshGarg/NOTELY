from flask import Flask, jsonify, request
from flask_cors import CORS


app = Flask(__name__)

# Enable CORS so your frontend can call this backend from another port/domain.
CORS(app)


# In-memory storage for now.
# Later, these can be replaced with MongoDB or any other database.
users = []
notes = []

# Simple counters so each new item gets a unique id.
next_user_id = 1
next_note_id = 1


def create_response(success, message, data=None, status_code=200):
    """Return a consistent JSON response."""
    return jsonify({
        "success": success,
        "message": message,
        "data": data
    }), status_code


def get_json_data():
    """Safely read JSON data from the request body."""
    return request.get_json(silent=True) or {}


def find_user_by_email(email):
    """Find a user in memory by email."""
    for user in users:
        if user["email"].lower() == email.lower():
            return user
    return None


def find_note_by_id(note_id):
    """Find a note in memory by note id."""
    for note in notes:
        if note["id"] == note_id:
            return note
    return None


def require_fields(data, field_names):
    """
    Check whether all required fields are present and non-empty.
    Returns a list of missing field names.
    """
    missing = []

    for field in field_names:
        value = data.get(field)
        if value is None or str(value).strip() == "":
            missing.append(field)

    return missing


def build_user_response(user):
    """Return only the basic user data we want to expose."""
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "role": user["role"],
        "roll_no": user.get("roll_no"),
        "semester": user.get("semester"),
        "course": user.get("course")
    }


@app.route("/", methods=["GET"])
def home():
    """Small health message for quick testing."""
    return create_response(True, "Flask backend is running")


@app.route("/student/signup", methods=["POST"])
def student_signup():
    """Create a new student user."""
    global next_user_id

    data = get_json_data()
    required_fields = ["name", "roll_no", "semester", "course", "email", "password"]
    missing = require_fields(data, required_fields)

    if missing:
        return create_response(False, f"Missing fields: {', '.join(missing)}", status_code=400)

    if find_user_by_email(data["email"]):
        return create_response(False, "Email already registered", status_code=400)

    new_user = {
        "id": next_user_id,
        "role": "student",
        "name": data["name"].strip(),
        "roll_no": data["roll_no"].strip(),
        "semester": str(data["semester"]).strip(),
        "course": data["course"].strip(),
        "email": data["email"].strip(),
        "password": data["password"].strip()
    }

    users.append(new_user)
    next_user_id += 1

    return create_response(True, "Student signup successful", build_user_response(new_user), 201)


@app.route("/teacher/signup", methods=["POST"])
def teacher_signup():
    """Create a new teacher user."""
    global next_user_id

    data = get_json_data()
    required_fields = ["name", "email", "password"]
    missing = require_fields(data, required_fields)

    if missing:
        return create_response(False, f"Missing fields: {', '.join(missing)}", status_code=400)

    if find_user_by_email(data["email"]):
        return create_response(False, "Email already registered", status_code=400)

    new_user = {
        "id": next_user_id,
        "role": "teacher",
        "name": data["name"].strip(),
        "roll_no": None,
        "semester": None,
        "course": None,
        "email": data["email"].strip(),
        "password": data["password"].strip()
    }

    users.append(new_user)
    next_user_id += 1

    return create_response(True, "Teacher signup successful", build_user_response(new_user), 201)


@app.route("/login", methods=["POST"])
def login():
    """Common login for both student and teacher."""
    data = get_json_data()
    required_fields = ["email", "password"]
    missing = require_fields(data, required_fields)

    if missing:
        return create_response(False, f"Missing fields: {', '.join(missing)}", status_code=400)

    user = find_user_by_email(data["email"])

    if not user or user["password"] != data["password"]:
        return create_response(False, "Invalid email or password", status_code=401)

    return create_response(True, "Login successful", {
        "role": user["role"],
        "user": build_user_response(user)
    })


@app.route("/notes/upload", methods=["POST"])
def upload_notes():
    """Upload notes. Only teachers are allowed to upload."""
    global next_note_id

    data = get_json_data()
    required_fields = [
        "teacher_email",
        "title",
        "subject",
        "course",
        "semester",
        "faculty_name",
        "content"
    ]
    missing = require_fields(data, required_fields)

    if missing:
        return create_response(False, f"Missing fields: {', '.join(missing)}", status_code=400)

    teacher = find_user_by_email(data["teacher_email"])

    if not teacher:
        return create_response(False, "Teacher not found", status_code=404)

    if teacher["role"] != "teacher":
        return create_response(False, "Only teachers can upload notes", status_code=403)

    new_note = {
        "id": next_note_id,
        "title": data["title"].strip(),
        "subject": data["subject"].strip(),
        "course": data["course"].strip(),
        "semester": str(data["semester"]).strip(),
        "faculty_name": data["faculty_name"].strip(),
        "content": data["content"].strip(),
        "uploaded_by": teacher["email"]
    }

    notes.append(new_note)
    next_note_id += 1

    return create_response(True, "Notes uploaded successfully", new_note, 201)


@app.route("/notes", methods=["GET"])
def get_notes():
    """Return notes filtered by semester."""
    semester = request.args.get("semester", "").strip()

    if not semester:
        return create_response(False, "semester query parameter is required", status_code=400)

    filtered_notes = [note for note in notes if note["semester"] == semester]

    return create_response(True, "Notes fetched successfully", filtered_notes)


@app.route("/notes/single", methods=["GET"])
def get_single_note():
    """Return a single note using note_id."""
    note_id = request.args.get("note_id", "").strip()

    if not note_id:
        return create_response(False, "note_id query parameter is required", status_code=400)

    if not note_id.isdigit():
        return create_response(False, "note_id must be a number", status_code=400)

    note = find_note_by_id(int(note_id))

    if not note:
        return create_response(False, "Note not found", status_code=404)

    return create_response(True, "Note fetched successfully", note)


def placeholder_ai_response(feature_name, content):
    """Return a simple dummy response for AI features."""
    preview = content[:120].strip()
    return {
        "feature": feature_name,
        "input_preview": preview,
        "result": f"Dummy {feature_name} generated successfully. Replace this with a real AI integration later."
    }


@app.route("/summarize", methods=["POST"])
def summarize():
    data = get_json_data()
    missing = require_fields(data, ["content"])

    if missing:
        return create_response(False, "content is required", status_code=400)

    return create_response(True, "Summary generated", placeholder_ai_response("summary", data["content"]))


@app.route("/generate-audio", methods=["POST"])
def generate_audio():
    data = get_json_data()
    missing = require_fields(data, ["content"])

    if missing:
        return create_response(False, "content is required", status_code=400)

    return create_response(True, "Audio response generated", placeholder_ai_response("audio", data["content"]))


@app.route("/generate-video", methods=["POST"])
def generate_video():
    data = get_json_data()
    missing = require_fields(data, ["content"])

    if missing:
        return create_response(False, "content is required", status_code=400)

    return create_response(True, "Video response generated", placeholder_ai_response("video", data["content"]))


@app.route("/extract-keywords", methods=["POST"])
def extract_keywords():
    data = get_json_data()
    missing = require_fields(data, ["content"])

    if missing:
        return create_response(False, "content is required", status_code=400)

    return create_response(
        True,
        "Keywords extracted",
        placeholder_ai_response("keywords", data["content"])
    )


@app.route("/generate-story", methods=["POST"])
def generate_story():
    data = get_json_data()
    missing = require_fields(data, ["content"])

    if missing:
        return create_response(False, "content is required", status_code=400)

    return create_response(True, "Story generated", placeholder_ai_response("story", data["content"]))


@app.route("/chat", methods=["POST"])
def chat():
    """Simple chatbot endpoint with a dummy reply."""
    data = get_json_data()
    missing = require_fields(data, ["message"])

    if missing:
        return create_response(False, "message is required", status_code=400)

    user_message = data["message"].strip()
    reply = f"Dummy AI reply: I received your message - '{user_message}'. Later you can connect a real chatbot here."

    return create_response(True, "Chat reply generated", {"reply": reply})


if __name__ == "__main__":
    # Add a small sample teacher and note so the APIs can be tested quickly.
    sample_teacher = {
        "id": 1,
        "role": "teacher",
        "name": "Demo Teacher",
        "roll_no": None,
        "semester": None,
        "course": None,
        "email": "teacher@example.com",
        "password": "123456"
    }

    users.append(sample_teacher)

    notes.append({
        "id": 1,
        "title": "Introduction to Python",
        "subject": "Python Programming",
        "course": "BCA",
        "semester": "1",
        "faculty_name": "Demo Teacher",
        "content": "Python basics, variables, loops, functions, and beginner-friendly examples.",
        "uploaded_by": "teacher@example.com"
    })

    next_user_id = 2
    next_note_id = 2

    app.run(debug=True, host="0.0.0.0", port=5000)
