# JobTrack

A full-stack job application tracking platform that helps you organize your job search, track applications, manage interviews, and import job opportunities directly from job posting URLs.

## 🚀 Overview

JobTrack is designed to provide a single place to manage the entire job application process.

Instead of keeping applications in spreadsheets or scattered notes, JobTrack allows users to:

- Create and manage job applications
- Track application status and progress
- Import job details from a job posting URL
- Manage interviews
- View application timelines and events
- Monitor job-search activity through a dashboard
- Access everything through a REST API
- Use the same backend with multiple clients, such as a web application and browser extension

## ✨ Features

### 🔐 Authentication

- Custom user model
- Email-based authentication
- JWT authentication
- Access and refresh tokens
- Protected API endpoints

### 💼 Job Applications

Create and manage job applications with information such as:

- Company
- Job title
- Location
- Employment type
- Salary
- Job description
- Application URL
- Application status
- Notes
- Application date

Supported application statuses include:

```text
Saved
Applied
Interview
Offer
Rejected
Withdrawn
```

### 🔗 Job URL Import

Paste a job posting URL and JobTrack attempts to extract the job information automatically.

```text
Job Posting URL
      ↓
URL Validation
      ↓
Fetch Job Page
      ↓
Extract Job Data
      ↓
Normalize Data
      ↓
Pre-fill Application
      ↓
User Reviews & Edits
      ↓
Save Application
```

The importer uses structured job-posting data when available and can fall back to additional extraction strategies.

### 📅 Interviews

Track interviews associated with applications, including:

- Interview date and time
- Interview type
- Interview status
- Interview notes
- Interview details

### 📝 Application Timeline

Application events provide a history of important changes and activities associated with an application.

Examples include:

```text
Application created
Application submitted
Interview scheduled
Interview completed
Status changed
Offer received
Application rejected
```

### 📊 Dashboard

The dashboard provides an overview of the user's job search, including:

- Total applications
- Applications by status
- Upcoming interviews
- Recent activity
- Application statistics

## 🏗️ Architecture

JobTrack follows a client-server architecture.

```text
┌─────────────────────┐
│    Next.js Web App  │
└──────────┬──────────┘
           │
           │ REST API
           ▼
┌─────────────────────┐
│    Django Backend   │
│    Django REST API  │
└──────────┬──────────┘
           │
     ┌─────┴─────┐
     ▼           ▼
 PostgreSQL   Job Importer
                 │
                 ▼
          Job Posting URL
```

The backend acts as the single source of truth for application data.

This allows multiple clients to interact with the same system, including:

- Web application
- Browser extension
- Future mobile application
- Other API clients

## 🛠️ Tech Stack

### Backend

- Python
- Django
- Django REST Framework
- Simple JWT
- PostgreSQL
- SQLite for local development
- Requests / HTTP client for URL fetching

### Frontend

- Next.js
- React
- TypeScript
- Tailwind CSS

### Authentication

- JWT
- Custom Django User model

## 📁 Backend Structure

```text
jobtrack-backend/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── accounts/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── ...
│
├── applications/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── ...
│
├── interviews/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── ...
│
├── imports/
│   ├── services/
│   ├── extractors/
│   ├── validators/
│   ├── models.py
│   ├── views.py
│   └── ...
│
├── common/
│   └── ...
│
├── manage.py
├── requirements.txt
└── README.md
```

## 🔌 API

The backend exposes a versioned REST API.

```text
/api/v1/
```

Main API areas include:

```text
/api/v1/auth/
/api/v1/applications/
/api/v1/imports/
/api/v1/interviews/
/api/v1/dashboard/
```

### Example

Create an application:

```http
POST /api/v1/applications/
Authorization: Bearer <access_token>
Content-Type: application/json
```

```json
{
  "company": "Example Company",
  "job_title": "Junior Software Engineer",
  "location": "Remote",
  "employment_type": "Full-Time",
  "status": "applied"
}
```

## 🔒 Security

JobTrack takes security into account at the API and job-import levels.

Important protections include:

- JWT authentication
- Protected user-specific resources
- Input validation
- URL validation
- SSRF protection for job URL imports
- Request timeouts
- Redirect limits
- Response-size limits
- Environment-based secret configuration

The job importer does **not** blindly fetch arbitrary URLs. URLs are validated before requests are made to reduce the risk of server-side request forgery.

## ⚙️ Local Development

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd jobtrack-backend
```

### 2. Create a virtual environment

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file:

```env
SECRET_KEY=your-secret-key
DEBUG=True

DATABASE_URL=your-database-url

# Optional - used for AI-assisted job extraction
GEMINI_API_KEY=your-api-key
```

Never commit your `.env` file to Git.

### 5. Run migrations

```bash
python manage.py migrate
```

### 6. Create a superuser

```bash
python manage.py createsuperuser
```

### 7. Start the development server

```bash
python manage.py runserver
```

The API will be available at:

```text
http://127.0.0.1:8000/
```

## 🧪 Testing

Run the Django test suite with:

```bash
python manage.py test
```

To test the job import functionality specifically:

```bash
python manage.py test imports
```

## 📖 API Documentation

API documentation is maintained separately so that developers can understand available endpoints, authentication requirements, request formats, and response structures.

Documentation can be found in:

```text
docs/
```

## 🗺️ Project Roadmap

### Completed

- [x] Custom user authentication
- [x] JWT authentication
- [x] Application management
- [x] Application statuses
- [x] Application events
- [x] Interview management
- [x] Job URL importing
- [x] Structured job-data extraction
- [x] API versioning
- [x] Backend tests

### Planned

- [ ] Browser extension
- [ ] Advanced dashboard analytics
- [ ] Application reminders
- [ ] Email notifications
- [ ] More job-board extraction strategies
- [ ] Improved AI-assisted extraction
- [ ] Mobile application
- [ ] Advanced search and filtering

## 🎯 Project Goals

The main goal of JobTrack is to make job searching more organized and less repetitive.

The project focuses on building a backend that is:

- Modular
- Secure
- Testable
- Easy to extend
- Client-independent
- Suitable for multiple applications consuming the same API

## 🤝 Contributing

Contributions are welcome.

1. Fork the repository
2. Create a feature branch

```bash
git checkout -b feature/your-feature
```

3. Make your changes
4. Add or update tests
5. Commit your changes

```bash
git commit -m "Add your feature"
```

6. Push the branch

```bash
git push origin feature/your-feature
```

7. Open a pull request

## 📄 License

This project is currently for educational and development purposes.

A formal open-source license can be added later.

---

**JobTrack** — Keep your job search organized. 🚀
