# B2T Voice Platform

A production-grade Conversational AI Voice Platform for handling inbound phone calls through Twilio, with Speech-to-Text (Whisper), Natural Language Understanding (Claude), and Text-to-Speech (ElevenLabs).

## 🏗️ Architecture

```
User Call → Twilio → B2T Backend → STT (Whisper) → NLU (Claude) → Flow Engine
                                                                           ↓
User Response ← Twilio ← TTS (ElevenLabs) ← Response Generation ← Flow Executor
```

## 🚀 Features

### ✅ Backend (Completed)
- **FastAPI** REST API with async support
- **PostgreSQL** database with SQLAlchemy ORM
- **Redis** for session state management
- **Twilio** integration for voice calls
- **OpenAI Whisper** for speech-to-text
- **Claude (Anthropic)** for natural language understanding
- **ElevenLabs** for high-quality text-to-speech
- **Flow Engine** with 5 core node types:
  - Start: Initial greeting
  - Intent: Intent classification with branching
  - Response: Play messages
  - Condition: Conditional logic
  - End: End call gracefully
- **Call Logs** with full transcripts and analytics
- **Flow Management** API for creating and managing flows

### 🔜 Frontend (Pending)
- Next.js 14 dashboard
- Visual flow designer with React Flow
- Call logs viewer
- Analytics dashboard

## 📦 Installation

### Prerequisites
- Docker & Docker Compose
- Python 3.11+
- Node.js 18+ (for frontend)
- ngrok (for local Twilio testing)

### API Keys Required
- Twilio Account (SID, Auth Token, Phone Number)
- OpenAI API Key (for Whisper)
- Anthropic API Key (for Claude)
- ElevenLabs API Key (for TTS)

### Setup Steps

#### 1. Clone and Configure

```bash
cd B2TVAPlatform/backend

# Copy environment template
cp .env.example .env

# Edit .env with your API keys
nano .env
```

Required `.env` variables:
```env
# Database
DATABASE_URL=postgresql+asyncpg://b2t_user:b2t_password@localhost:5432/b2t_platform

# Redis
REDIS_URL=redis://localhost:6379/0

# API Keys
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here
ELEVENLABS_API_KEY=your_elevenlabs_key_here

# Twilio
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_token
TWILIO_PHONE_NUMBER=+1234567890

# Webhook URL (update with ngrok URL in development)
WEBHOOK_BASE_URL=http://localhost:8000
```

#### 2. Start Infrastructure

```bash
# Start PostgreSQL and Redis
docker-compose up -d

# Verify containers are running
docker-compose ps
```

#### 3. Install Python Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### 4. Initialize Database

```bash
# Run migrations
alembic upgrade head

# Seed sample data (creates 3 example flows)
python -m app.utils.seed_data
```

#### 5. Start Backend Server

```bash
# Development mode with auto-reload
uvicorn app.main:app --reload --port 8000

# The API will be available at:
# - API: http://localhost:8000
# - Docs: http://localhost:8000/docs
# - Health: http://localhost:8000/health
```

#### 6. Expose Webhooks with ngrok

```bash
# In a new terminal
ngrok http 8000

# Copy the HTTPS URL (e.g., https://abc123.ngrok.io)
# Update .env:
WEBHOOK_BASE_URL=https://abc123.ngrok.io
```

#### 7. Configure Twilio

1. Go to [Twilio Console](https://console.twilio.com/)
2. Select your phone number
3. Under "Voice Configuration":
   - **A Call Comes In**: Webhook
   - **URL**: `https://your-ngrok-url.ngrok.io/webhooks/twilio/incoming`
   - **HTTP**: POST
4. Under "Status Callback URL":
   - **URL**: `https://your-ngrok-url.ngrok.io/webhooks/twilio/status`

## 🧪 Testing

### Test the API

```bash
# Health check
curl http://localhost:8000/health

# List flows
curl http://localhost:8000/flows/

# Get flow by ID (use ID from seed data)
curl http://localhost:8000/flows/{flow_id}

# List calls
curl http://localhost:8000/calls/
```

### Test End-to-End Call Flow

1. **Assign Flow to Phone Number**:
```bash
# Get a flow ID from the seeded data
curl http://localhost:8000/flows/ | jq

# Update the flow to add your Twilio number
curl -X PUT http://localhost:8000/flows/{flow_id} \
  -H "Content-Type: application/json" \
  -d '{
    "phone_numbers": ["+1234567890"]
  }'

# Publish the flow
curl -X POST http://localhost:8000/flows/{flow_id}/publish
```

2. **Call Your Twilio Number**:
   - Call your Twilio number from your phone
   - You should hear the greeting from the flow
   - Speak your response (e.g., "hello")
   - The system will:
     - Transcribe your speech (Whisper)
     - Understand intent (Claude)
     - Execute next flow node
     - Respond with TTS (ElevenLabs)

3. **View Call Logs**:
```bash
# List recent calls
curl http://localhost:8000/calls/

# Get call details with transcript
curl http://localhost:8000/calls/{call_id}

# Export calls to CSV
curl http://localhost:8000/calls/export/csv > calls.csv
```

## 📊 API Documentation

Once the server is running, visit:
- **Interactive API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

### Key Endpoints

#### Flows
- `GET /flows/` - List all flows
- `POST /flows/` - Create new flow
- `GET /flows/{id}` - Get flow details
- `PUT /flows/{id}` - Update flow
- `DELETE /flows/{id}` - Delete flow
- `POST /flows/{id}/publish` - Publish flow
- `POST /flows/{id}/activate` - Activate flow

#### Calls
- `GET /calls/` - List calls with filters
- `GET /calls/{id}` - Get call details
- `GET /calls/export/csv` - Export to CSV
- `GET /calls/stats/summary` - Get statistics

#### Webhooks (Twilio)
- `POST /webhooks/twilio/incoming` - Incoming call handler
- `POST /webhooks/twilio/gather` - Speech input handler
- `POST /webhooks/twilio/status` - Call status updates
- `POST /webhooks/twilio/recording` - Recording completed

## 🔧 Development

### Project Structure

```
backend/
├── app/
│   ├── main.py                    # FastAPI app
│   ├── config.py                  # Settings
│   ├── database.py                # Database config
│   ├── api/routes/                # API endpoints
│   │   ├── webhooks.py           # Twilio webhooks
│   │   ├── flows.py              # Flow management
│   │   └── calls.py              # Call logs
│   ├── core/                      # Core business logic
│   │   ├── session_manager.py    # Session state
│   │   └── flow_executor.py      # Flow engine
│   ├── services/                  # External services
│   │   ├── stt/                  # Speech-to-Text
│   │   ├── tts/                  # Text-to-Speech
│   │   ├── nlu/                  # Natural Language Understanding
│   │   └── telephony/            # Twilio integration
│   ├── models/                    # Database models
│   ├── schemas/                   # Pydantic schemas
│   └── utils/                     # Utilities
├── alembic/                       # Database migrations
├── tests/                         # Tests
├── requirements.txt
└── docker-compose.yml
```

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-cov

# Run tests
pytest

# With coverage
pytest --cov=app --cov-report=html
```

### Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## 📝 Sample Flows

Three sample flows are created during seeding:

1. **Simple Greeting Flow**: Basic greeting with hello/goodbye
2. **Customer Support Flow**: Account, billing, and technical support routing
3. **Appointment Scheduling Flow**: Schedule, modify, or cancel appointments

Access these flows via the API or (coming soon) the visual flow designer.

## 🐛 Troubleshooting

### Database Connection Issues
```bash
# Check if PostgreSQL is running
docker-compose ps

# Check logs
docker-compose logs postgres

# Restart containers
docker-compose restart
```

### Redis Connection Issues
```bash
# Test Redis connection
redis-cli ping

# Check Redis logs
docker-compose logs redis
```

### Twilio Webhook Not Receiving Calls
1. Verify ngrok is running: `curl https://your-url.ngrok.io/health`
2. Check Twilio webhook configuration
3. Check backend logs: Look for "Incoming call received"
4. Verify WEBHOOK_BASE_URL in .env matches ngrok URL

### STT/TTS/NLU Errors
1. Verify API keys in .env
2. Check API quotas/limits
3. Monitor logs for specific errors

## 💰 Cost Estimates

For 1000 calls/day (avg 3 minutes each):

| Service | Monthly Cost |
|---------|--------------|
| OpenAI Whisper (STT) | ~$180 |
| Claude API (NLU) | ~$150 |
| ElevenLabs (TTS) | ~$330 |
| Twilio | ~$600 |
| Infrastructure | ~$50 (local) |
| **Total** | **~$1,310/month** |

Development testing: ~$5-10/month

## 📚 Next Steps

1. ✅ **Backend Complete** - All core features implemented
2. 🔜 **Frontend** - Build Next.js dashboard with flow designer
3. 🔜 **Advanced Nodes** - Add API Call, Database, Transfer nodes
4. 🔜 **Custom NLU Training** - Add custom intent training
5. 🔜 **Analytics** - Advanced analytics dashboard
6. 🔜 **Azure Deployment** - Deploy to Azure Container Apps

## 🤝 Contributing

This is a demonstration platform built with Claude Code. Feel free to extend and customize for your use case.

## 📄 License

MIT License - See LICENSE file for details

---

Built with ❤️ using Claude Code
