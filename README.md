# Medical Centre AI Agent

A modern healthcare web application with an AI-powered receptionist for appointment booking. Built with FastAPI (Python) backend and vanilla HTML/CSS/JS frontend.

## 🏥 Features

- **Medical Centre Website**: Professional landing page with department information
- **Live Chat Interface**: Real-time WebSocket chat with AI receptionist
- **n8n Integration**: External AI agent communication via webhook
- **Responsive Design**: Works on desktop and mobile devices
- **Supabase-Ready**: Architecture prepared for database integration

## 📁 Project Structure

```
Medical Centre AI Agent/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Environment configuration
│   ├── routers/
│   │   ├── pages.py         # HTML page routes
│   │   ├── departments.py   # Department API
│   │   └── chat.py          # WebSocket chat handler
│   ├── services/
│   │   └── n8n_client.py    # n8n webhook integration
│   ├── models/
│   │   └── schemas.py       # Pydantic models
│   └── static/
│       ├── css/styles.css
│       └── js/chat.js
├── templates/
│   └── index.html
├── requirements.txt
├── .env.example
└── README.md
```

## 🚀 Quick Start

### 1. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env and add your n8n webhook URL
```

### 4. Run the Application

```bash
uvicorn app.main:app --reload
```

Visit http://localhost:8000 in your browser.

## 🔧 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Main webpage |
| GET | `/departments` | List of departments |
| GET | `/health` | Health check |
| WebSocket | `/ws/chat/{session_id}` | Real-time chat |

## 📡 n8n Integration

### Request Format (FastAPI → n8n)

```json
{
  "session_id": "uuid-here",
  "user_message": "I need to book an appointment",
  "known_patient_data": {
    "name": "John Doe",
    "email": "john@example.com"
  }
}
```

### Response Format (n8n → FastAPI)

```json
{
  "reply": "You are booked with Cardiology on Tuesday at 10:30am.",
  "status": "confirmed",
  "department": "Cardiology",
  "appointment_time": "2026-02-03T10:30:00"
}
```

**Status Values:**
- `pending` - Conversation ongoing
- `confirmed` - Booking successful
- `error` - Something went wrong

## 🎨 Departments

The application includes these mock departments:

- General Practice
- Cardiology
- Dermatology
- Paediatrics
- Orthopaedics
- Mental Health

## 🔒 Security Notes

- Patient data is NOT logged
- CORS is configured (adjust for production)
- WebSocket connections are session-based
- Environment variables for sensitive config

## 📝 Future Enhancements

- [ ] Supabase integration for data persistence
- [ ] User authentication
- [ ] Appointment history
- [ ] Email notifications
- [ ] SMS reminders

## 📄 License

MIT License
# Medical-Centre-AI-Agent
