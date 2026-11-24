import os
import json
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory, redirect

app = Flask(__name__, static_folder=".", template_folder=".")

LOCAL_DATA_FILE = os.path.join(os.path.dirname(__file__), "data.json")
IS_VERCEL = bool(os.environ.get("VERCEL"))
DATA_FILE = "/tmp/data.json" if IS_VERCEL else LOCAL_DATA_FILE

INITIAL_WORKERS = [
    {
        "id": 1,
        "name": "Ramesh Kumar",
        "role": "Plumber",
        "profession": "Plumber",
        "phone": "9876543210",
        "email": "ramesh@example.com",
        "address": "Anna Nagar, Chennai",
        "rating": 4.8
    },
    {
        "id": 2,
        "name": "Kannan",
        "role": "Weaver",
        "profession": "Weaver",
        "phone": "9876543211",
        "email": "kannan@example.com",
        "address": "Kanchipuram, Tamil Nadu",
        "rating": 4.7
    },
    {
        "id": 3,
        "name": "Priya Tailors",
        "role": "Tailor",
        "profession": "Tailor",
        "phone": "9876543212",
        "email": "priya@example.com",
        "address": "T. Nagar, Chennai",
        "rating": 4.9
    },
    {
        "id": 4,
        "name": "Meena",
        "role": "Housekeeper",
        "profession": "Housekeeper",
        "phone": "9876543213",
        "email": "meena@example.com",
        "address": "Velachery, Chennai",
        "rating": 4.6
    },
    {
        "id": 5,
        "name": "Ravi Electricals",
        "role": "Electrician",
        "profession": "Electrician",
        "phone": "9876543214",
        "email": "ravi@example.com",
        "address": "Tambaram, Chennai",
        "rating": 4.8
    },
    {
        "id": 6,
        "name": "Suresh Carpenter",
        "role": "Carpenter",
        "profession": "Carpenter",
        "phone": "9876543215",
        "email": "suresh@example.com",
        "address": "Porur, Chennai",
        "rating": 4.7
    },
    {
        "id": 7,
        "name": "Vijay Paint Works",
        "role": "Painter",
        "profession": "Painter",
        "phone": "9876543216",
        "email": "vijay@example.com",
        "address": "Adyar, Chennai",
        "rating": 4.7
    },
    {
        "id": 8,
        "name": "Mohan Builders",
        "role": "Mason",
        "profession": "Mason",
        "phone": "9876543217",
        "email": "mohan@example.com",
        "address": "Guindy, Chennai",
        "rating": 4.8
    },
    {
        "id": 9,
        "name": "Bala Motors",
        "role": "Motor Mechanic",
        "profession": "Motor Mechanic",
        "phone": "9876543218",
        "email": "bala@example.com",
        "address": "Ambattur, Chennai",
        "rating": 4.6
    },
    {
        "id": 10,
        "name": "Karthik Auto Care",
        "role": "Vehicle Mechanic",
        "profession": "Vehicle Mechanic",
        "phone": "9876543219",
        "email": "karthik@example.com",
        "address": "Chromepet, Chennai",
        "rating": 4.8
    }
]

CATEGORIES = [
    "Plumber",
    "Electrician",
    "Carpenter",
    "Mason",
    "Painter",
    "Tailor",
    "Weaver",
    "Housekeeper",
    "Motor Mechanic",
    "Vehicle Mechanic",
    "Car Mechanic",
    "AC Technician",
    "Handicraft Worker"
]

def load_data():
    target_file = DATA_FILE if os.path.exists(DATA_FILE) else LOCAL_DATA_FILE
    if os.path.exists(target_file):
        try:
            with open(target_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                return (
                    data.get("workers", INITIAL_WORKERS),
                    data.get("bookings", []),
                    data.get("chat_messages", {}),
                    data.get("general_chat", [])
                )
        except Exception as e:
            print("Error loading data file:", e)
    return (
        list(INITIAL_WORKERS),
        [],
        {
            "1": [
                {"sender": "worker", "name": "Ramesh Kumar", "text": "Hello! How can I help you with plumbing today?"}
            ]
        },
        [
            {"name": "LocalPro Connect Admin", "text": "Welcome to LocalPro Connect community chat!"}
        ]
    )

workers, bookings, chat_messages, general_chat = load_data()

# Ensure integer keys for chat_messages if stored as string in JSON
chat_messages = {int(k) if str(k).isdigit() else k: v for k, v in chat_messages.items()}

def save_data():
    try:
        data = {
            "workers": workers,
            "bookings": bookings,
            "chat_messages": chat_messages,
            "general_chat": general_chat
        }
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print("Error saving data file:", e)

# ----------------- CORS SUPPORT -----------------
@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    return response

# ----------------- PAGE ROUTES -----------------
@app.route("/")
@app.route("/index.html")
def index_page():
    return send_from_directory(".", "index.html")

@app.route("/content")
@app.route("/content.html")
def content_page():
    return send_from_directory(".", "content.html")

# ----------------- BACKWARD COMPATIBLE HTML FORM ROUTES -----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        role = request.form.get("role", "") or request.form.get("profession", "")
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        email = request.form.get("email", "").strip()

        try:
            rating = float(request.form.get("rating", "5"))
        except ValueError:
            rating = 5.0

        if name and phone and address:
            new_id = max([w["id"] for w in workers], default=0) + 1
            new_worker = {
                "id": new_id,
                "name": name,
                "role": role or "Handicraft Worker",
                "profession": role or "Handicraft Worker",
                "phone": phone,
                "email": email,
                "address": address,
                "rating": max(1.0, min(5.0, rating))
            }
            workers.append(new_worker)
            save_data()
        return redirect("/content.html")
    return redirect("/index.html#register")

@app.route("/book/<int:worker_id>", methods=["GET", "POST"])
def book(worker_id):
    worker = next((w for w in workers if w["id"] == worker_id), None)
    if not worker:
        return redirect("/content.html")

    if request.method == "POST":
        customer = request.form.get("customer", "") or request.form.get("name", "")
        phone = request.form.get("phone", "")
        date = request.form.get("date", "")
        time = request.form.get("time", "")
        address = request.form.get("address", "") or request.form.get("description", "")

        new_booking = {
            "id": int(datetime.now().timestamp() * 1000),
            "workerId": worker_id,
            "workerName": worker["name"],
            "workerRole": worker["role"],
            "customer": customer.strip(),
            "phone": phone.strip(),
            "date": date,
            "time": time,
            "address": address.strip(),
            "description": address.strip(),
            "createdAt": datetime.now().isoformat()
        }
        bookings.append(new_booking)
        save_data()
        return redirect("/index.html#booking")
    return redirect("/content.html")

@app.route("/chat/<int:worker_id>", methods=["GET", "POST"])
def chat(worker_id):
    if request.method == "POST":
        message = request.form.get("message", "").strip()
        if message:
            if worker_id not in chat_messages:
                chat_messages[worker_id] = []
            chat_messages[worker_id].append({
                "sender": "user",
                "name": "You",
                "text": message
            })
            save_data()
    return redirect("/content.html")

# ----------------- REST API ENDPOINTS -----------------
@app.route("/api/categories", methods=["GET"])
def get_categories():
    return jsonify(CATEGORIES)

@app.route("/api/workers", methods=["GET"])
def get_workers():
    search = request.args.get("search", "").strip().lower()
    category = request.args.get("category", "").strip().lower()

    results = workers
    if search:
        results = [
            w for w in results
            if search in w["name"].lower()
            or search in (w.get("role") or "").lower()
            or search in (w.get("profession") or "").lower()
            or search in (w.get("address") or "").lower()
        ]
    if category:
        results = [
            w for w in results
            if (w.get("role") or "").lower() == category
            or (w.get("profession") or "").lower() == category
        ]
    return jsonify(results)

@app.route("/api/workers/<int:worker_id>", methods=["GET"])
def get_worker(worker_id):
    worker = next((w for w in workers if w["id"] == worker_id), None)
    if not worker:
        return jsonify({"error": "Worker not found"}), 404
    return jsonify(worker)

@app.route("/api/workers", methods=["POST", "OPTIONS"])
def add_worker_api():
    if request.method == "OPTIONS":
        return "", 204

    data = request.get_json(silent=True) or request.form.to_dict()
    name = (data.get("name") or "").strip()
    role = (data.get("role") or data.get("profession") or "Other").strip()
    phone = (data.get("phone") or "").strip()
    address = (data.get("address") or "").strip()
    email = (data.get("email") or "").strip()

    try:
        rating = float(data.get("rating", 5.0))
    except (TypeError, ValueError):
        rating = 5.0

    if not name or not phone or not address:
        return jsonify({"error": "Name, phone, and address are required."}), 400

    new_id = max([w["id"] for w in workers], default=0) + 1
    new_worker = {
        "id": new_id,
        "name": name,
        "role": role,
        "profession": role,
        "phone": phone,
        "email": email,
        "address": address,
        "rating": round(max(1.0, min(5.0, rating)), 1)
    }
    workers.append(new_worker)
    save_data()
    return jsonify(new_worker), 201

@app.route("/api/workers/<int:worker_id>", methods=["PUT", "OPTIONS"])
def update_worker_api(worker_id):
    if request.method == "OPTIONS":
        return "", 204

    worker = next((w for w in workers if w["id"] == worker_id), None)
    if not worker:
        return jsonify({"error": "Worker not found"}), 404

    data = request.get_json(silent=True) or request.form.to_dict()
    if "name" in data and data["name"].strip():
        worker["name"] = data["name"].strip()
    if "role" in data or "profession" in data:
        val = (data.get("role") or data.get("profession") or "").strip()
        if val:
            worker["role"] = val
            worker["profession"] = val
    if "phone" in data and data["phone"].strip():
        worker["phone"] = data["phone"].strip()
    if "address" in data and data["address"].strip():
        worker["address"] = data["address"].strip()
    if "email" in data:
        worker["email"] = data["email"].strip()
    if "rating" in data:
        try:
            worker["rating"] = round(float(data["rating"]), 1)
        except (TypeError, ValueError):
            pass

    save_data()
    return jsonify(worker)

@app.route("/api/workers/<int:worker_id>", methods=["DELETE", "OPTIONS"])
def delete_worker_api(worker_id):
    if request.method == "OPTIONS":
        return "", 204

    global workers
    workers = [w for w in workers if w["id"] != worker_id]
    save_data()
    return jsonify({"success": True})

# ----------------- BOOKING APIS -----------------
@app.route("/api/bookings", methods=["GET"])
def get_bookings():
    return jsonify(bookings)

@app.route("/api/bookings", methods=["POST", "OPTIONS"])
def add_booking_api():
    if request.method == "OPTIONS":
        return "", 204

    data = request.get_json(silent=True) or request.form.to_dict()
    customer = (data.get("customer") or data.get("name") or "").strip()
    worker_id = data.get("workerId")
    phone = (data.get("phone") or "").strip()
    date = (data.get("date") or "").strip()
    time = (data.get("time") or "").strip()
    address = (data.get("address") or data.get("description") or "").strip()

    if not customer or not worker_id or not date or not time:
        return jsonify({"error": "Missing required booking details."}), 400

    try:
        worker_id = int(worker_id)
    except ValueError:
        pass

    worker = next((w for w in workers if w["id"] == worker_id), None)
    worker_name = worker["name"] if worker else data.get("workerName", "Worker")
    worker_role = worker["role"] if worker else data.get("workerRole", "Service")

    new_booking = {
        "id": int(datetime.now().timestamp() * 1000),
        "customer": customer,
        "workerId": worker_id,
        "workerName": worker_name,
        "workerRole": worker_role,
        "phone": phone,
        "date": date,
        "time": time,
        "address": address,
        "description": address,
        "createdAt": datetime.now().isoformat()
    }
    bookings.append(new_booking)
    save_data()
    return jsonify(new_booking), 201

# ----------------- CHAT APIS -----------------
@app.route("/api/chat", methods=["GET"])
def get_general_chat():
    return jsonify(general_chat)

@app.route("/api/chat", methods=["POST", "OPTIONS"])
def add_general_chat():
    if request.method == "OPTIONS":
        return "", 204

    data = request.get_json(silent=True) or request.form.to_dict()
    name = (data.get("name") or "User").strip()
    text = (data.get("text") or data.get("message") or "").strip()

    if not text:
        return jsonify({"error": "Message is required."}), 400

    msg = {
        "name": name,
        "text": text,
        "timestamp": datetime.now().strftime("%I:%M %p")
    }
    general_chat.append(msg)
    save_data()
    return jsonify(msg), 201

@app.route("/api/chat/<int:worker_id>", methods=["GET"])
def get_worker_chat(worker_id):
    worker = next((w for w in workers if w["id"] == worker_id), None)
    if worker_id not in chat_messages:
        default_greeting = f"Hello! I am {worker['name']} ({worker['role']}). How can I help you today?" if worker else "Hello! How can I help you?"
        chat_messages[worker_id] = [
            {"sender": "worker", "name": worker["name"] if worker else "Worker", "text": default_greeting}
        ]
        save_data()
    return jsonify(chat_messages.get(worker_id, []))

@app.route("/api/chat/<int:worker_id>", methods=["POST", "OPTIONS"])
def add_worker_chat(worker_id):
    if request.method == "OPTIONS":
        return "", 204

    data = request.get_json(silent=True) or request.form.to_dict()
    text = (data.get("message") or data.get("text") or "").strip()
    name = (data.get("name") or "You").strip()

    if not text:
        return jsonify({"error": "Message is required."}), 400

    if worker_id not in chat_messages:
        chat_messages[worker_id] = []

    user_msg = {"sender": "user", "name": name, "text": text}
    chat_messages[worker_id].append(user_msg)

    # Optional simulated reply from worker
    worker = next((w for w in workers if w["id"] == worker_id), None)
    worker_name = worker["name"] if worker else "Worker"
    reply_msg = {
        "sender": "worker",
        "name": worker_name,
        "text": f"Thank you for contacting me! I have received your message: \"{text}\". I will be in touch shortly."
    }
    chat_messages[worker_id].append(reply_msg)
    save_data()

    return jsonify({"messages": chat_messages[worker_id], "reply": reply_msg}), 201

# ----------------- MAIN SERVER RUNNER -----------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "True").lower() in ("true", "1")
    print("\n" + "=" * 62)
    print("🚀 LocalPro Connect Server Running Successfully!")
    print(f"🌐 Main Portal:     http://localhost:{port}/ (index.html)")
    print(f"⚡ Interactive Hub: http://localhost:{port}/content.html")
    print(f"🔌 REST API:        http://localhost:{port}/api/workers")
    print("=" * 62 + "\n")
    app.run(debug=debug, host="0.0.0.0", port=port)
