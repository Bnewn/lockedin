# Locked In - Pomodoro Productivity Tracker
Locked In is a web-based Pomodoro productivity tracker that helps users manage their time effectively using the Pomodoro Technique. Users can customize timer durations, track tasks, and monitor their daily productivity.

## Features
- User authentication with secure password hashing
- Password change functionality
- Customizable Pomodoro timer settings (work/break durations)
- Task management (add, complete, delete)
- Automatic cycling between work and break sessions
- Session tracking with database logging
- Light/dark mode theme toggle
- Responsive design for mobile and desktop


### Languages Used
- **Backend:** Python, Flask, and SQLite
- **Frontend:** HTML, JavaScript, and CSS

## How to Run
1. Install dependencies: `pip install -r requirements.txt`
2. Run the application: `python app.py`


## Database Schema
- **users:** Stores user credentials, timer preferences, and settings
- **tasks:** User's task list with completion status
- **sessions:** Logged Pomodoro sessions for future analytics


### Description
Locked In is a full-stack web application built with Python Flask that helps users manage their time effectively using the Pomodoro technique. The application combines task management, customizable timer settings, and session tracking to create a comprehensive productivity tool. Users can create accounts, organize their tasks, run focus sessions with automatic work-break cycling, and customize their Pomodoro intervals to match their personal workflow. The project demonstrates proficiency in web development through the use of Flask routing, SQLite database management, user authentication, and responsive front-end development.

The application begins with a secure user authentication system that implements password hashing using Werkzeug's security utilities. New users can register with unique usernames, and returning users can log in to access their dashboard. The authentication system includes session management to maintain user state across the application, and users can securely change their passwords at any time. All authentication routes include comprehensive input validation to prevent SQL injection attacks and ensure data integrity.

The core functionality revolves around the Pomodoro timer, which users can fully customize through the settings page. Unlike rigid timer applications, Locked In allows users to adjust work duration, short break duration, long break duration, and the number of work sessions before triggering a long break. These settings are stored in the SQLite database and persist across sessions, with sensible defaults (25-minute work, 5-minute short break, 15-minute long break, and long breaks every 4 sessions) following the traditional Pomodoro Technique. The timer intelligently cycles through work and break periods, automatically transitioning between session types and providing clear visual feedback about the current session state. Users can start, pause, reset, or skip sessions, giving them complete control over their workflow.

Task management is seamlessly integrated into the productivity workflow. Users can create, complete, and delete tasks from their dashboard, with all tasks stored persistently in the database and associated with their user account. The task system uses a clean relational database design with foreign key constraints ensuring data integrity. On the timer page, users can select which task they're working on, creating a direct connection between their focus sessions and their to-do list. This association is logged in the sessions table, allowing users to track which tasks received their attention during each Pomodoro session. Tasks marked as complete are visually distinguished on the dashboard but remain in the system, providing a sense of accomplishment.

Overall, Locked In is a comprehensive web application that synthesizes concepts from CS50's curriculum including web development with Flask, database design and SQL, user authentication and security, front-end development with HTML/CSS/JavaScript, session management, and form validation. The application solves a real-world problem—time management and productivity—while demonstrating the ability to design and implement a complete full-stack web application from scratch. The clean code organization, security-conscious implementation, and user-focused design make Locked In both a functional productivity tool and a strong demonstration of web development competency.

#### Video Demo: <https://youtube.com/shorts/xFCPFee2XNU?feature=share>
