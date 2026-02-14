# HostelKV - Hostel Management System

A complete web-based hostel management system with student and admin roles, built with Flask, Tailwind CSS, and MongoDB Atlas.

## Features

### Student
- **Authentication**: Register with Full Name, Roll Number (unique), and hashed password
- **Login**: Sign in using Roll Number and Password
- **Dashboard**: View profile, room allocation, and complaints
- **Profile**: View full details and room info
- **Complaints**: Raise tickets with Title and Description
- **Complaint Status**: Track Pending/Resolved status

### Admin
- **Authentication**: Separate admin login (hardcoded: `admin` / `admin123`)
- **Dashboard**: Overview of students, rooms, and complaints
- **Students**: View all registered students
- **Rooms**: Allocate rooms, view Occupied/Vacant status
- **Complaints**: View all complaints, change status (Pending ↔ Resolved)

## Tech Stack

- **Frontend**: HTML + Tailwind CSS (with Tabler Icons)
- **Backend**: Python Flask
- **Database**: MongoDB Atlas
- **Security**: Werkzeug password hashing, Flask sessions

## Project Structure

```
hostel kv/
├── app/
│   ├── __init__.py          # App factory, MongoDB init
│   ├── db.py                # DB helpers, indexes
│   ├── utils/
│   │   └── auth.py          # Login/role decorators
│   ├── blueprints/
│   │   ├── auth/            # Register, login, logout
│   │   ├── student/         # Dashboard, profile, complaints
│   │   └── admin/           # Admin dashboard, rooms, complaints
│   └── templates/           # HTML templates
├── app.py                   # Entry point
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

### 1. Prerequisites

- Python 3.8+
- MongoDB Atlas account

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Variables

Copy `.env.example` to `.env` and configure:

```env
MONGO_URI=mongodb+srv://<user>:<password>@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
MONGO_DB_NAME=hostel_management
SECRET_KEY=your-secret-key-here
```

### 4. Run the Application

```bash
python app.py
```

Visit **http://localhost:5000**

## Default Admin Credentials

- **Username**: `admin`
- **Password**: `admin123`

## Database Collections

| Collection  | Description                    |
|-------------|--------------------------------|
| `users`     | Students (role: student)       |
| `rooms`     | Room numbers, occupancy        |
| `complaints`| Student complaint tickets      |

## Deploy on Vercel

1. **Push your code** to a Git repository (GitHub, GitLab, or Bitbucket).

2. **Import on Vercel**: Go to [vercel.com/new](https://vercel.com/new), import the repository, and leave the default settings (Vercel detects Flask from `app.py`).

3. **Set environment variables** in the Vercel project (Settings → Environment Variables):

   | Name           | Value |
   |----------------|--------|
   | `MONGO_URI`    | Your MongoDB Atlas connection string (e.g. `mongodb+srv://user:pass@cluster.xxxxx.mongodb.net/?retryWrites=true&w=majority`) |
   | `MONGO_DB_NAME`| `hostel_management` (or your DB name) |
   | `SECRET_KEY`   | A long random string for Flask sessions |

4. **Redeploy** after saving the variables. Your app will be live at `https://your-project.vercel.app`.

**CLI deploy (optional):**

```bash
npm i -g vercel
vercel login
vercel
```

Add the same environment variables when prompted or in the Vercel dashboard.

## License

MIT
# Hostel-Management-System
# Hostel_Management_KVSR
# Hostel_Management_KVSR
