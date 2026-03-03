Project Management System with AI Chatbot

Overview

This is a full-stack Project Management System built using Flask and MongoDB, designed to manage projects, tasks, team collaboration, and real-time discussions.

The system supports multiple user roles:

Admin

📊 Project Manager

Team Member

Additionally, it includes an AI-powered Project Management Chatbot that allows team members to interact with tasks and projects using natural language.

Tech Stack

Backend: Flask (Python)

Database: MongoDB (PyMongo)

Frontend: HTML, Jinja2 Templates

AI Integration: LLaMA3 (Local model via Ollama API)

File Uploads: Local static storage

Session Management: Flask Sessions

Main application entry point:
main.py


main

Core Features
Role-Based Authentication

Admin login

Project Manager login

Team Member login

Account verification system

Session-based access control

Project Management

Project Managers can:

Create projects

Assign team members

Set deadlines & budgets

Update project details

View project status

Team Members can:

View assigned projects

Access project details

Participate in discussions

Task Management

Create tasks under projects

Assign tasks to team members

Update task status:

Assigned

Started

In-progress

Completed

Edit task details

View tasks by project

Discussion & Collaboration

Each task supports:

Discussion threads

Slack-style messages

File attachments

Role-based message tracking

Timestamped conversations

AI Project Management Chatbot

The system includes a natural language chatbot that allows users to query project data.

Supported Commands:

✔ Show my tasks

✔ Show my tasks today

✔ Show pending tasks

✔ Show task status <task_name>

✔ Who created task <task_name>

✔ Show my projects

✔ Tasks in project <project_name>

✔ Show task details <task_name>

✔ Greetings

The chatbot:

Detects user intent

Extracts project/task names dynamically

Queries MongoDB

Returns formatted HTML response cards

It uses:

Local LLaMA3 model via Ollama

Intent classification

Slot extraction logic

Fallback keyword detection

Project Structure
Project-Management-System/
│
├── main.py
├── templates/
├── static/
│   └── discussion/
├── MongoDB collections
└── README.md
Database Collections

admin

projectmanagers

team_members

projects

tasks

discussions

Each collection is structured for scalable document-based storage using MongoDB.

Setup Instructions
1️.Install Dependencies

pip install flask pymongo requests

2️.Install & Run MongoDB

Make sure MongoDB is running locally:

mongod

3️.Install Ollama & Run LLaMA3

Install Ollama and run:

ollama run llama3

Ensure API is available at:

http://localhost:11434

4️.Run Application
python main.py

Application runs at:

http://127.0.0.1:5000

Security Notes

Current version is for development/demo purposes.

Recommended production improvements:

Password hashing (bcrypt)

JWT authentication

Role-based middleware validation

File upload validation

Input sanitization

Environment variable config for secrets

Production server (Gunicorn + Nginx)

Scalability Highlights

Document-based MongoDB architecture

Role-driven query filtering

Modular chatbot intent system

Expandable task & discussion system

Clean separation of concerns

Future Enhancements

Real-time notifications (WebSockets)

Dashboard analytics

Task priority system

Kanban board UI

Docker + Kubernetes deployment

Cloud-hosted AI model

Email alerts

 Author

Full Stack Developer
Project & Task Automation Systems
AI-integrated Enterprise Applications
