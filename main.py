import re
from datetime import datetime
from bson import ObjectId
from flask import Flask, render_template, request, redirect, session, jsonify
import pymongo
import json

import os
import  requests
from werkzeug.utils import secure_filename

my_client=pymongo.MongoClient("mongodb://localhost:27017")
my_database=my_client["project_management_project"]
admin_collection=my_database["admin"]
projectmanagers_collection=my_database["projectmanagers"]
team_members_collection=my_database["team_members"]
projects_collection=my_database["projects"]
tasks_collection=my_database["tasks"]
discussion_collection=my_database["discussions"]

APP_ROOT=os.path.dirname(os.path.abspath(__file__))
Discussions_PATH=APP_ROOT+"/static/discussion"

app=Flask(__name__)
app.secret_key="hello"

admin_username = "admin"
admin_password = "admin"

try:
    count = admin_collection.count_documents({"username": admin_username, "password": admin_password})
    if count == 0:
        admin_collection.insert_one({"username": admin_username, "password": admin_password})
except Exception as e:
    print("⚠️ Warning: Could not connect to MongoDB. Skipping default admin creation.")
    print("Error:", e)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/admin_login")
def admin_login():
    return render_template("admin_login.html")

@app.route("/admin_login_action",methods=['post'])
def admin_login_action():
    username=request.form.get("username")
    password=request.form.get("password")
    if username==admin_username and password==admin_password:
        session["role"]="admin"
        return redirect("/admin_home")
    else:
        return render_template("message.html", message="Invalid Login Details")

@app.route("/admin_home")
def admin_home():
    if session.get("role") == "admin":
        return render_template("admin_home.html")
    else:
        return redirect("/admin_login")

@app.route("/projectmanager_login")
def projectmanager_login():
    return render_template("projectmanager_login.html")

@app.route("/projectmanager_login_action", methods=['POST'])
def projectmanager_login_action():
    email = request.form.get("email")
    password = request.form.get("password")

    query = {"email": email, "password": password}
    manager = projectmanagers_collection.find_one(query)

    if manager:
        if manager["status"] == "UNVERIFIED":
            return render_template("message.html", message="Account Not Verified")
        else:
            session['project_manager_id'] = str(manager['_id'])
            session['role'] = 'project_manager'

            return redirect("/projectmanager_home")
    else:
        return render_template("message.html", message="Invalid Login Details")

@app.route("/projectmanager_register")
def projectmanager_register():
    return render_template("projectmanager_register.html")

@app.route("/projectmanager_registration_action", methods=['post'])
def projectmanager_registration_action():
    name = request.form.get("name")
    email = request.form.get("email")
    password = request.form.get("password")
    phone = request.form.get("phone")
    state=request.form.get("state")
    city=request.form.get("city")
    zipcode=request.form.get("zipcode")

    query = {"email": email}
    count = projectmanagers_collection.count_documents(query)
    if count > 0:
        return render_template("message.html", message="Duplicate Email Address")

    query = {"phone": phone}
    count = projectmanagers_collection.count_documents(query)
    if count > 0:
         return render_template("message.html", message="Duplicate Phone Number")

    query = {"name": name, "email": email, "password": password, "phone":phone, "state": state, "city": city, "zipcode": zipcode,"status":"UNVERIFIED"}
    projectmanagers_collection.insert_one(query)
    return render_template("message.html", message="project manager Registration Successful")

@app.route("/projectmanager_home")
def projectmanager_home():
    return render_template("/projectmanager_home.html")

@app.route("/projectmanager_status")
def projectmanager_status():
    project_manager_id = request.args.get('project_manager_id')
    status = request.args.get('status')

    if status == "UNVERIFIED":
        projectmanagers_collection.update_one({"_id": ObjectId(project_manager_id)},{"$set": {"status": "VERIFIED"}})
    else:
        projectmanagers_collection.update_one({"_id": ObjectId(project_manager_id)},{"$set": {"status": "UNVERIFIED"}})

    return redirect("/projectmanagers")

@app.route("/projectmanagers")
def projectmanagers():
    if "role" in session and session["role"] == "admin":
        managers = list(projectmanagers_collection.find())
        return render_template("projectmanagers.html", projectmanagers=managers)
    return redirect("/admin_home")

@app.route("/teammember_login")
def teammember_login():
    return render_template("teammember_login.html")

@app.route("/teammember_login_action",methods=['post'])
def teammember_login_action():
    email = request.form.get("email")
    password = request.form.get("password")
    teammember = team_members_collection.find_one({"email": email, "password": password})

    if teammember:
        if teammember["status"] == "UNVERIFIED":
            return render_template("message.html", message="Account Not Verified")
        else:
            session['team_member_id'] = str(teammember['_id'])
            session['role'] = 'team_member'

            return redirect("/teammember_home")
    else:
        return render_template("message.html", message="Invalid Login Details")

@app.route("/teammember_home")
def teammember_home():
    return render_template("teammember_home.html")

@app.route("/teammember_register")
def teammember_register():
    return render_template("/teammember_register.html")

@app.route("/teammember_registration_action",methods=['post'])
def teammember_registration_action():
    first_name=request.form.get("first_name")
    last_name = request.form.get("last_name")
    email=request.form.get("email")
    password = request.form.get("password")
    phone=request.form.get("phone")
    city=request.form.get("city")
    zipcode=request.form.get("zipcode")

    query={"email":email}
    count=team_members_collection.count_documents(query)
    if count>0:
        return render_template("message.html",message="Duplicate Email Address")

    query={"phone":phone}
    count=team_members_collection.count_documents(query)
    if count>0:
        return render_template("message.html", message="Duplicate Phone Number")

    query={"first_name":first_name,"last_name":last_name,"email":email,"password":password,"phone":phone,"city":city,"zipcode":zipcode,"status":"UNVERIFIED"}
    team_members_collection.insert_one(query)

    return render_template("message.html", message="Team Member Registration Successful")

@app.route("/teamemember_status")
def teamemember_status():
    team_member_id = request.args.get('team_member_id')
    status = request.args.get('status')

    if status == "UNVERIFIED":
        team_members_collection.update_one({"_id": ObjectId(team_member_id)},{"$set": {"status": "VERIFIED"}})
    else:
        team_members_collection.update_one({"_id": ObjectId(team_member_id)},{"$set": {"status": "UNVERIFIED"}})

    return redirect("/teammembers")

@app.route("/teammembers")
def teammembers():
    if "role" in session and session["role"] == "admin":
        teammembers = list(team_members_collection.find())
        return render_template("teammembers.html", teammembers=teammembers)
    return redirect("/admin_home")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route('/projects')
def projects():
    return render_template('projects.html')

@app.route('/projects_list')
def projects_list():
    sender_id = None
    # manager_id = session['project_manager_id']
    # projects = list(projects_collection.find({
    #     "project_manager_id": ObjectId(manager_id)
    # }))
    # project_manager_id = request.args.get("project_manager_id")
    # query = {"project_manager_id": ObjectId(project_manager_id)}
    # project_managers = projectmanagers_collection.find(query)
    # project_managers = list(project_managers)
    # query = {"status": "VERIFIED"}
    # team_members = teammembers_collection.find(query)
    # team_members = list(team_members)
    # query = {}
    # projects = projects_collection.find(query)
    if session['role'] == "team_member":
        team_member_id = ObjectId(session["team_member_id"])
        sender_id = team_member_id
        query = {
            "team_members": {
                "$elemMatch": {
                    "team_member_id": team_member_id
                }
            }
        }

    elif session['role'] == 'admin':
        query = {}

    elif session['role'] == 'project_manager':
        sender_id = session['project_manager_id']
        query = {"project_manager_id": ObjectId(sender_id)}

    else:
        query = {}

    projects = list(projects_collection.find(query))

    return render_template("projects_list.html",
                           str=str,
                           projects=projects,
                           get_project_manager_name_by_project_manager_id=get_project_manager_name_by_project_manager_id,
                           get_team_members_by_team_member_id=get_team_members_by_team_member_id,
                           get_user_details_by_id=get_user_details_by_id,
                           sender_id=sender_id)

def get_team_members_by_team_member_id(team_member_id):
    print(team_member_id)
    query={'_id':team_member_id}
    team_members=team_members_collection.find_one(query)
    return team_members

@app.route("/team_member")
def team_member():
    message = request.args.get('message')
    return render_template("team_member_login.html",message=message)

def get_user_details_by_id(user_id):
    query = {'_id': ObjectId(user_id)}
    user = team_members_collection.find_one(query)
    if user:
        print("Team member result:", user)
        return {
            "name": f"{user.get('first_name', 'Unknown')} {user.get('last_name', '')}",
            "email": user.get("email", "Not available"),
            "phone": user.get("phone", "Not available")
        }

    user = projectmanagers_collection.find_one(query)
    if user:
        print("Project manager result:", user)
        return {
            "name": f"{user.get('first_name', 'Unknown')} {user.get('last_name', '')}",
            "email": user.get("email", "Not available"),
            "phone": user.get("phone", "Not available")
        }

    return {
        "name": "Unknown",
        "email": "Not available",
        "phone": "Not available"
    }

@app.route("/add_project")
def add_project():
    team_members = team_members_collection.find({"status": "VERIFIED"})
    team_members = list(team_members)
    print(team_members)

    return render_template("add_project.html",team_members=team_members)

@app.route("/add_project_action",methods=['post'])
def add_project_action():
    project_name = request.form['project_name']
    start_date = request.form['start_date']
    deadline = request.form['deadline']
    timeline = request.form['timeline']
    budget = request.form['budget']
    manager_id = session['project_manager_id']
    team_members_ids = request.form.getlist('team_members_ids')

    data = {
        "project_name": project_name,
        "start_date": start_date,
        "deadline": deadline,
        "timeline": timeline,
        "budget": budget,
        "created_at":datetime.now(),
        "project_manager_id": ObjectId(manager_id)
    }
    results = projects_collection.insert_one(data)
    project_id=results.inserted_id

    assign_team_members = request.form.getlist("team_member_id")
    for member_id in assign_team_members:
        team_member = {
            "team_member_id": ObjectId(member_id),
        }
        projects_collection.update_one(
            {"_id": project_id},
            {"$push": {"team_members": team_member}}
        )
    return redirect('/projects_list')

def get_project_manager_name_by_project_manager_id(project_manager_id):
    query={'_id':ObjectId(project_manager_id)}
    project_managers=projectmanagers_collection.find_one(query)
    return project_managers

# def get_manager_by_id(manager_id):
#     return projectmanagers_collection.find_one({"_id": ObjectId(manager_id)})
#
# def get_team_member_by_id(team_member_id):
#    return teammembers_collection.find_one({"_id": ObjectId(team_member_id)})

@app.route("/add_task")
def add_task():
    project_id = request.args.get("project_id")
    team_members = list(team_members_collection.find({"status": "VERIFIED"}))
    tasks = list(tasks_collection.find({"project_id": ObjectId(project_id)}))
    return render_template("add_task.html", project_id=project_id, team_members=team_members, tasks=tasks,get_project_manager_name_by_project_manager_id=get_project_manager_name_by_project_manager_id,
        get_project_name_by_project_id=get_project_name_by_project_id,
        get_user_details_by_id=get_user_details_by_id)

@app.route("/add_task_action", methods=["POST"])
def add_task_action():
    task_name = request.form['task_name']
    description = request.form['description']
    team_member_id = request.form['team_member_id']
    project_id = request.form['project_id']
    team_members_ids = request.form.getlist('team_members_ids')

    manager_id = session['project_manager_id']   # From session

    data = {
        "task_name": task_name,
        "description": description,
        "project_id": ObjectId(project_id),
        "assigned_to": ObjectId(team_member_id),
        "project_manager_id": ObjectId(manager_id),
        "created_at": datetime.now(),
        "status": "Assigned"
    }
    results = tasks_collection.insert_one(data)
    task_id = results.inserted_id

    assign_team_members = request.form.getlist("team_member_id")
    for member_id in assign_team_members:
        team_member = {
            "team_member_id": ObjectId(member_id),
        }
        tasks_collection.update_one(
            {"_id": task_id},
            {"$push": {"team_members": team_member}}
        )
    return redirect('/projects_list')

@app.route('/tasks')
def tasks():
    sender_id = None
    if session["role"] == "team_member":
        team_member_id = ObjectId(session["team_member_id"])
        sender_id = team_member_id
        query = {
            "team_members": {
                "$elemMatch": {
                    "team_member_id": team_member_id
                }
            }
        }
    elif session['role'] == 'admin':
        query = {}
    elif session['role'] == 'project_manager':
        sender_id = session['project_manager_id']
        query = {"project_manager_id": sender_id}
    else:
        query = {}

    tasks = list(tasks_collection.find(query))
    return render_template("add_task.html", str=str, tasks=tasks,team_member=team_member,
                           get_project_manager_name_by_project_manager_id=get_project_manager_name_by_project_manager_id,
                           get_team_members_by_team_member_id=get_team_members_by_team_member_id, get_user_details_by_id=get_user_details_by_id,get_project_name_by_project_id=get_project_name_by_project_id, sender_id=sender_id)

def get_project_name_by_project_id(project_id):
    query={'_id':ObjectId(project_id)}
    projects=projects_collection.find_one(query)
    return projects

@app.route("/update_task_status")
def update_task_status():
    task_id = request.args.get("task_id")
    status = request.args.get("status")

    task = tasks_collection.find_one({"_id": ObjectId(task_id)})

    if not task:
        return render_template("message.html", message="Task not found.")

    if status == "Started":
        tasks_collection.update_one(
            {"_id": ObjectId(task_id)},
            {"$set": {"status": "Started"}}
        )
        return render_template("message.html", message="Task Started Successfully")

    elif status == "In-progress":
        tasks_collection.update_one(
            {"_id": ObjectId(task_id)},
            {"$set": {"status": "In-progress"}}
        )
        return render_template("message.html", message="Task is now In Progress")

    elif status == "Completed":
        tasks_collection.update_one(
            {"_id": ObjectId(task_id)},
            {"$set": {"status": "Completed"}}
        )
        return render_template("message.html", message="Task Completed Successfully")
    else:
        return render_template("message.html", message="Invalid Task Status")


@app.route("/discussions")
def discussions():
    task_id = request.args.get("task_id")
    discussions = discussion_collection.find({"task_id": ObjectId(task_id)})

    return render_template("discussions.html",get_time_format=get_time_format,get_manager_by_id=get_manager_by_id,task_id=task_id,discussions=discussions,get_team_member_by_id=get_team_member_by_id)


def get_time_format(date):
    if date!="":
        date = datetime.strptime(str(date), "%Y-%m-%d %H:%M:%S.%f")
        return date
    else:
        return ""


@app.route("/add_discussion_action", methods=["POST"])
def add_discussion_action():
    task_id = request.form.get("task_id")
    title = request.form.get("title")
    discussion = request.form.get("discussion")

    date = datetime.now()

    # Insert discussion first (without slacks)
    result = discussion_collection.insert_one({
        "discussion": discussion,
        "task_id": ObjectId(task_id),
        "title": title,
        "date": date,
        "slacks": []   # ← initialize as an empty array
    })

    discussion_id = result.inserted_id
    
    if session['role']=='team_member':
        team_member_id = ObjectId(session["team_member_id"])
        slack_obj = {
            "team_member_id":team_member_id,
            "discussion_id": discussion_id,
            "message": "",
            "upload_files": ""
        }

        # Push slack into array
        discussion_collection.update_one(
            {"_id": discussion_id},
            {"$push": {"slacks": slack_obj}}
        )

    elif session['role']=='project_manager':
        project_manager_id = ObjectId(session["project_manager_id"])
        slack_obj = {
            "project_manager_id":project_manager_id,
            "discussion_id": discussion_id,
            "message": "",
            "upload_files": ""
        }

        # Push slack into array
        discussion_collection.update_one(
            {"_id": discussion_id},
            {"$push": {"slacks": slack_obj}}
        )

    # Create slack object

    return redirect("/discussions?task_id=" + str(task_id))


def get_team_member_by_id(member_id):
    member = team_members_collection.find_one({"_id": ObjectId(member_id)})
    return member

def get_manager_by_id(manager_id):

    manager = projectmanagers_collection.find_one({"_id": ObjectId(manager_id)})
    print(manager)
    return manager

@app.route("/add_slack_message", methods=["POST"])
def add_slack_message():
    discussion_id = request.form.get("discussion_id")
    message = request.form.get("message", "")
    file = request.files.get("file")
    task_id = request.form.get("task_id")

    # DEFAULT
    file_url = ""

    # FILE UPLOAD HANDLING
    if file and file.filename != "":
        filename = file.filename
        save_path = os.path.join(Discussions_PATH, filename)
        file.save(save_path)

        # URL path saved in DB
        file_url = "/static/discussion/" + filename

    # SLACK OBJECT
    if session['role'] == 'project_manager':
        slack_obj = {
            "project_manager_id": ObjectId(session["project_manager_id"]),
            "message": message,
            "upload_files": file_url,
            "date": datetime.now()
        }

        # PUSH INTO ARRAY
        discussion_collection.update_one(
            {"_id": ObjectId(discussion_id)},
            {"$push": {"slacks": slack_obj}}
        )
    elif session['role']=='team_member':
        slack_obj = {
            "team_member_id": ObjectId(session["team_member_id"]),
            "message": message,
            "upload_files": file_url,
            "date": datetime.now()
        }

        # PUSH INTO ARRAY
        discussion_collection.update_one(
            {"_id": ObjectId(discussion_id)},
            {"$push": {"slacks": slack_obj}}
        )

    return redirect("/discussions?task_id=" + str(task_id))

@app.route("/edit_projects_list")
def edit_projects_list():
    if "project_manager_id" not in session:
        return redirect("/projectmanager_login")

    project_id = request.args.get("project_id")
    project = projects_collection.find_one({"_id": ObjectId(project_id)})

    if not project:
        return render_template("message.html", message="Project not found")

    return render_template("edit_projects_list.html", project=project)


@app.route("/update_projects_list_action", methods=["POST"])
def update_projects_list_action():
    if "project_manager_id" not in session:
        return redirect("/projectmanager_login")

    project_id = request.form.get("project_id")
    project_name = request.form.get("project_name")
    description = request.form.get("description")
    start_date = request.form.get("start_date")
    end_date = request.form.get("end_date")
    status = request.form.get("status")

    # Update project in DB
    projects_collection.update_one(
        {"_id": ObjectId(project_id)},
        {
            "$set": {
                "project_name": project_name,
                "description": description,
                "start_date": start_date,
                "end_date": end_date,
                "status": status
            }
        }
    )

    return redirect("/projects_list")

@app.route("/edit_task")
def edit_task():
    if "project_manager_id" not in session:
        return redirect("/projectmanager_login")

    task_id = request.args.get("task_id")
    task = tasks_collection.find_one({"_id": ObjectId(task_id)})

    if not task:
        return render_template("message.html", message="Task not found")

    return render_template("edit_task.html", task=task)

@app.route("/update_task_action", methods=["POST"])
def update_task_action():
    if "project_manager_id" not in session:
        return redirect("/projectmanager_login")

    task_id = request.form.get("task_id")
    task_name = request.form.get("task_name")
    description = request.form.get("description")

    task = tasks_collection.find_one({"_id": ObjectId(task_id)})
    project_id = task['project_id']

    tasks_collection.update_one(
        {"_id": ObjectId(task_id)},
        {
            "$set": {
                "task_name": task_name,
                "description": description
            }
        }
    )
    return redirect(f"/add_task?project_id={project_id}")



def detect_pm_intent(message):
    prompt = f"""
    You are an intent classifier for a Project Management Chatbot.

    Classify the message into ONE of these intents only:

    SHOW_MY_TASKS
    SHOW_PENDING_TASKS
    TASKS_BY_PROJECT
    WHO_CREATED_TASK
    TASK_DETAILS
    SHOW_TASK_STATUS
    SHOW_MY_PROJECTS
    GREETING
    UNKNOWN

    User message: "{message}"

    Return only the intent name.
    """

    res = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": "llama3", "prompt": prompt, "stream": False}
    )
    return res.json()["response"].strip().upper()


def _fallback_after_keyword(raw_message, lower_message, keywords):
    """
    Try to extract the name that comes after any of the keywords.
    Returns '' if nothing found.
    """
    # 1) Try quoted name: "..." or '...'
    m = re.search(r'["\']([^"\']{1,200})["\']', raw_message)
    if m:
        return m.group(1).strip()

    # 2) For each keyword, split on the first occurrence and return rest
    for kw in keywords:
        if kw in lower_message:
            try:
                after = raw_message.split(kw, 1)[1].strip()
                # strip punctuation common at end
                after = after.strip(" :.-?")

                # if user wrote "task Bookings status", try to remove trailing words like 'status'
                # take first token group that looks like a name phrase (stop at " status", " in ", " for ", " of ")
                stop_tokens = [" status", " in ", " for ", " of ", " created", " creator", " by "]
                for st in stop_tokens:
                    idx = after.lower().find(st)
                    if idx != -1:
                        after = after[:idx].strip()
                return after
            except Exception:
                continue
    return ""

def _ci_find_task_by_name(name):
    """Case-insensitive find for task by name using regex start-to-end."""
    return tasks_collection.find_one({"task_name": {"$regex": f"^{re.escape(name)}$", "$options": "i"}})

def _ci_find_project_by_name(name):
    return projects_collection.find_one({"project_name": {"$regex": f"^{re.escape(name)}$", "$options": "i"}})

@app.route("/pm_chat", methods=["POST"])
def pm_chat():
    # Message versions
    raw_message = request.json.get("message", "") or ""
    lower_message = raw_message.lower()

    print("RAW:", raw_message)
    print("LOWER:", lower_message)

    # Login check
    team_member_id = session.get("team_member_id")
    if not team_member_id:
        return jsonify({"reply": "You must log in to use the Task Assistant."})
    team_member_id = ObjectId(team_member_id)

    # Intent + slots
    intent = detect_pm_intent(lower_message).strip().upper()
    slots = extract_pm_slots(raw_message) or {}
    # ensure keys exist
    slots.setdefault("task_name", "")
    slots.setdefault("project_name", "")

    # ---------- card helpers (unchanged) ------------
    def task_card(t):
        return f"""
        <div style='
           border:1px solid #d1d9ff;
            border-radius:10px;
            padding:12px;
            background:#ffffff;
            margin-bottom:10px;
        '>
            <b>Task:</b> {t.get('task_name', '')}<br>
            <b>Status:</b> {t.get('status', '')}<br>
            <b>Created:</b> {t.get('created_at', '')}<br>
        </div>
        """

    def project_card(p):
        return f"""
        <div style='
            border:1px solid #d1d9ff;
            border-radius:10px;
            padding:12px;
            background:#ffffff;
            margin-bottom:10px;
        '>
            <b>Project:</b> {p.get('project_name', '')}<br>
            <b>Created on:</b> {p.get('created_at', 'No description')}<br>
        </div>
        """

    # ----------------- HANDLERS ------------------------

    # 1) SHOW_MY_TASKS (supports "today")
    if intent == "SHOW_MY_TASKS":
        tasks = list(tasks_collection.find({"team_members.team_member_id": team_member_id}))
        if "today" in lower_message:
            from datetime import datetime
            today = datetime.today().strftime("%Y-%m-%d")
            tasks = [t for t in tasks if str(t.get("created_at","")).startswith(today)]
        if not tasks:
            return jsonify({"reply": "You have no tasks assigned."})
        html = "<h3 style='color:#0052cc;'>Your Tasks</h3>"
        for t in tasks:
            html += task_card(t)
        return jsonify({"reply": html})

    # 2) SHOW_PENDING_TASKS
    if intent == "SHOW_PENDING_TASKS":
        tasks = list(tasks_collection.find({"status": {"$in": ["Assigned","In-progress","Started","Pending"]}}))
        if not tasks:
            return jsonify({"reply": "No pending tasks found."})
        html = "<h3 style='color:#ff8800;'>Pending Tasks</h3>"
        for t in tasks:
            html += task_card(t)
        return jsonify({"reply": html})

    # 3) TASK_DETAILS
    if intent == "TASK_DETAILS":
        # try slot -> fallback after keywords like "task" or "details of task"
        task_name = slots.get("task_name", "").strip()
        if not task_name:
            task_name = _fallback_after_keyword(raw_message, lower_message, ["task", "details of task", "task details", "details"])
        if not task_name:
            return jsonify({"reply": "Please specify the task name."})
        task = _ci_find_task_by_name(task_name)
        if not task:
            return jsonify({"reply": f"No task found named '{task_name}'."})
        return jsonify({"reply": task_card(task)})

    # 4) WHO_CREATED_TASK
    if intent == "WHO_CREATED_TASK":
        task_name = slots.get("task_name", "").strip()
        if not task_name:
            task_name = _fallback_after_keyword(raw_message, lower_message, ["task", "created task", "creator of", "who created", "who made"])
        if not task_name:
            return jsonify({"reply": "Please specify a valid task name."})
        task = _ci_find_task_by_name(task_name)
        if not task:
            return jsonify({"reply": f"No task found named '{task_name}'."})
        pm = projectmanagers_collection.find_one({"_id": ObjectId(task["project_manager_id"])})
        if not pm:
            return jsonify({"reply": "Project manager not found."})
        return jsonify({"reply": f"Task <b>{task['task_name']}</b> was created by <b>{pm.get('name', pm.get('project_manager_name','Unknown'))}</b>."})

    # 5) TASKS_BY_PROJECT
    if intent == "TASKS_BY_PROJECT":
        project_name = slots.get("project_name", "").strip()
        if not project_name:
            project_name = _fallback_after_keyword(raw_message, lower_message, ["project", "project:", "in project", "for project"])
        if not project_name:
            return jsonify({"reply": "Please specify the project name."})
        project = _ci_find_project_by_name(project_name)
        if not project:
            return jsonify({"reply": f"No project found named '{project_name}'."})
        tasks = list(tasks_collection.find({"project_id": project["_id"]}))
        if not tasks:
            return jsonify({"reply": f"No tasks found for '{project_name}'."})
        html = f"<h3 style='color:#00892b;'>Tasks in {project['project_name']}</h3>"
        for t in tasks:
            html += task_card(t)
        return jsonify({"reply": html})

    # 6) SHOW_MY_PROJECTS
    if intent == "SHOW_MY_PROJECTS":
        projects = list(projects_collection.find({"team_members.team_member_id": team_member_id}))
        if not projects:
            return jsonify({"reply": "You are not part of any projects."})
        html = "<h3 style='color:#0070dd;'>Your Projects</h3>"
        for p in projects:
            html += project_card(p)
        return jsonify({"reply": html})

    # 7) SHOW_TASK_STATUS
    if intent == "SHOW_TASK_STATUS":
        task_name = slots.get("task_name", "").strip()

        # Fallback extractor (improved)
        if not task_name:
            task_name = extract_task_name_fallback(raw_message, lower_message)

        if not task_name:
            return jsonify({"reply": "Please specify the task name."})

        # Case-insensitive DB lookup
        task = _ci_find_task_by_name(task_name)
        if not task:
            return jsonify({"reply": f"No task found named '{task_name}'."})

        return jsonify({
            "reply": f"Status of <b>{task['task_name']}</b>: <b>{task.get('status', '')}</b>."
        })

    # 8) GREETING
    if intent == "GREETING":
        return jsonify({"reply": "Hello 👋! You can ask:\n<br>• Show my tasks\n• Show pending tasks\n• My projects\n• Status of task XYZ\n• Tasks in project ABC"})

    # DEFAULT
    return jsonify({"reply": "Sorry, I didn’t understand. Try: 'Show my tasks' or 'My projects'."})


def extract_pm_slots(message):
    prompt = f""" Extract slot values from the message. Slots: - project_name - task_name Message: 
    "{message}" IMPORTANT RULES: - Do NOT change the case of words. 
    - Return task_name and project_name EXACTLY as typed in the message. 
    - If missing, return empty string. 
    Return JSON only like:
     {{"project_name": "...", "task_name": "..."}} """
    res = requests.post( "http://localhost:11434/api/generate",
                         json={"model": "llama3", "prompt": prompt, "stream": False} )
    try: return json.loads(res.json()["response"])
    except:
        return {"project_name": "", "task_name": ""}

def extract_task_name_fallback(raw_message, lower_message):
    msg = lower_message

    # Remove keywords cleanly
    remove_words = ["show", "task", "status of", "status", "task status"]
    for w in remove_words:
        msg = msg.replace(w, "")

    msg = msg.strip()

    # Capitalize original way
    if msg:
        return raw_message.replace("Show", "").replace("show", "") \
                          .replace("task", "").replace("status", "") \
                          .strip().title()

    return ""


#
# ✔ Show my tasks
# ✔ Show my tasks today
# ✔ Show pending tasks
# ✔ Show task status <task>
# ✔ Who created task <task>
# ✔ Show my projects
# ✔ Tasks in project <project>
# ✔ Show task details <task>
# ✔ Greetings


app.run(debug=True)
