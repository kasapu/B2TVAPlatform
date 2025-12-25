# B2T Voice Platform - Complete Setup Guide

This guide will walk you through setting up the complete B2T Voice Platform from scratch.

## 🎯 What You'll Build

A production-ready conversational AI voice platform that:
- Receives inbound phone calls via Twilio
- Transcribes speech using OpenAI Whisper
- Understands intent with Claude AI
- Responds with natural voice via ElevenLabs
- Manages conversation flows visually
- Tracks all calls with full transcripts

## 📋 Prerequisites

### Required
- **Docker & Docker Compose** (for PostgreSQL & Redis)
- **Python 3.11+** (for backend)
- **Node.js 18+** (for frontend)
- **ngrok** (for local Twilio testing)

### API Keys Needed
- ✅ Twilio Account (get from [twilio.com](https://twilio.com))
  - Account SID
  - Auth Token
  - Phone Number (buy a number in console)
- ✅ OpenAI API Key (get from [platform.openai.com](https://platform.openai.com))
- ✅ Anthropic API Key (get from [console.anthropic.com](https://console.anthropic.com))
- ✅ ElevenLabs API Key (get from [elevenlabs.io](https://elevenlabs.io))

## 🚀 Step-by-Step Setup

### Step 1: Clone and Navigate

```bash
cd ~/B2TVAPlatform
```

You should see:
```
B2TVAPlatform/
├── backend/
├── frontend/
├── README.md
└── SETUP_GUIDE.md (this file)
```

---

### Step 2: Backend Setup

#### 2.1 Configure Environment

```bash
cd backend

# Copy environment template
cp .env.example .env

# Edit with your API keys
nano .env
```

**Edit `.env` with your actual keys:**
```env
# Database (keep these defaults for local Docker)
DATABASE_URL=postgresql+asyncpg://b2t_user:b2t_password@localhost:5432/b2t_platform
REDIS_URL=redis://localhost:6379/0

# API Keys (REPLACE WITH YOUR KEYS)
OPENAI_API_KEY=sk-...your_key_here
ANTHROPIC_API_KEY=sk-ant-...your_key_here
ELEVENLABS_API_KEY=...your_key_here

# Twilio (REPLACE WITH YOUR CREDENTIALS)
TWILIO_ACCOUNT_SID=AC...your_sid_here
TWILIO_AUTH_TOKEN=...your_token_here
TWILIO_PHONE_NUMBER=+1234567890

# Webhook URL (update later with ngrok URL)
WEBHOOK_BASE_URL=http://localhost:8000

# App Settings (keep defaults)
APP_ENV=development
DEBUG=true
CORS_ORIGINS=http://localhost:3000
```

#### 2.2 Start Infrastructure

```bash
# Start PostgreSQL and Redis with Docker
docker-compose up -d

# Verify containers are running
docker-compose ps

# You should see:
# - b2t-postgres (healthy)
# - b2t-redis (healthy)
```

#### 2.3 Install Python Dependencies

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# This will install:
# - FastAPI, SQLAlchemy, Alembic
# - OpenAI, Anthropic, ElevenLabs SDKs
# - Twilio, Redis, PostgreSQL drivers
```

#### 2.4 Initialize Database

```bash
# Run database migrations
alembic upgrade head

# Seed sample data (creates 3 example flows)
python -m app.utils.seed_data

# You should see:
# - "Flow created: Simple Greeting Flow"
# - "Flow created: Customer Support Flow"
# - "Flow created: Appointment Scheduling Flow"
```

#### 2.5 Test Backend

```bash
# Start the API server
uvicorn app.main:app --reload --port 8000

# In a new terminal, test the API:
curl http://localhost:8000/health

# Expected response:
# {"status":"healthy","app":"B2T Voice Platform","version":"1.0.0","environment":"development"}

# Test flows endpoint:
curl http://localhost:8000/flows/ | jq

# You should see 3 sample flows
```

**Keep this terminal running!** The backend needs to stay active.

---

### Step 3: Expose Backend with ngrok

In a **new terminal**:

```bash
# Start ngrok
ngrok http 8000

# You'll see output like:
# Forwarding    https://abc123.ngrok.io -> http://localhost:8000
```

**Copy the HTTPS URL** (e.g., `https://abc123.ngrok.io`)

Now update your backend `.env`:
```bash
cd backend
nano .env

# Change:
WEBHOOK_BASE_URL=https://abc123.ngrok.io
```

Restart the backend (Ctrl+C and run `uvicorn app.main:app --reload` again).

**Keep ngrok running!** This exposes your local backend to Twilio.

---

### Step 4: Configure Twilio

1. Go to [Twilio Console](https://console.twilio.com/)
2. Navigate to **Phone Numbers** → **Manage** → **Active Numbers**
3. Click on your phone number
4. Scroll to **Voice Configuration**:
   - **A Call Comes In**: Select **Webhook**
   - **URL**: `https://your-ngrok-url.ngrok.io/webhooks/twilio/incoming`
   - **HTTP**: **POST**
5. Scroll to **Status Callback URL** (optional but recommended):
   - **URL**: `https://your-ngrok-url.ngrok.io/webhooks/twilio/status`
6. Click **Save**

---

### Step 5: Assign Flow to Phone Number

```bash
# Get list of flows
curl http://localhost:8000/flows/ | jq

# Copy the ID of "Simple Greeting Flow" (looks like: "12345678-1234-1234-1234-123456789012")

# Update the flow to add your Twilio phone number
curl -X PUT http://localhost:8000/flows/YOUR_FLOW_ID_HERE \
  -H "Content-Type: application/json" \
  -d '{
    "phone_numbers": ["+1234567890"]
  }'

# Replace YOUR_FLOW_ID_HERE with actual UUID
# Replace +1234567890 with your Twilio number

# Publish the flow (make it active)
curl -X POST http://localhost:8000/flows/YOUR_FLOW_ID_HERE/publish
```

---

### Step 6: Test the Call Flow! 🎉

1. **Call your Twilio number** from your phone
2. **You should hear**: "Thank you for calling B2T Platform. How can I help you today?"
3. **Say something** like: "Hello" or "I need help"
4. **The system will**:
   - Transcribe your speech (Whisper)
   - Understand your intent (Claude)
   - Generate a response
   - Speak back to you (ElevenLabs)

**Monitor the backend logs** in your terminal to see the processing in real-time!

---

### Step 7: View Call Logs

```bash
# List all calls
curl http://localhost:8000/calls/ | jq

# Get detailed call info (copy call ID from above)
curl http://localhost:8000/calls/YOUR_CALL_ID_HERE | jq

# You'll see:
# - Full transcript of the conversation
# - NLU results (intent, confidence, entities)
# - Call duration and status
```

---

### Step 8: Frontend Setup (Optional)

In a **new terminal**:

```bash
cd ../frontend

# Install dependencies
npm install

# Copy environment file
cp .env.local.example .env.local

# Start development server
npm run dev

# Open browser to:
# http://localhost:3000
```

You'll see a dashboard with:
- Call statistics
- Recent calls
- Active flows
- Quick start guide

---

## 🎨 What's Included

### ✅ Backend (Fully Functional)
- FastAPI REST API with async support
- PostgreSQL database with call logs and flow definitions
- Redis session management
- **STT**: OpenAI Whisper integration
- **NLU**: Claude AI for intent classification
- **TTS**: ElevenLabs for natural voice synthesis
- **Flow Engine**: Supports 5 core node types
  - Start (greeting)
  - Intent (classification with branching)
  - Response (TTS playback)
  - Condition (conditional logic)
  - End (graceful termination)
- Twilio webhook integration
- Full API documentation at `http://localhost:8000/docs`

### ✅ Frontend (Dashboard Complete)
- Next.js 14 with TypeScript
- Tailwind CSS + shadcn/ui components
- Dashboard with stats and recent calls
- API client for backend communication

### 🔜 Coming Soon
- Visual flow designer (drag-and-drop)
- Call logs viewer with transcripts
- Advanced node types (API Call, Database, Transfer)
- Analytics dashboard

---

## 🧪 Testing Different Scenarios

### Test 1: Simple Conversation
1. Call your number
2. Say: "Hello"
3. System responds: "Hello! I'm here to assist you..."
4. Say: "Help me"
5. System responds: "I can help you with various tasks..."
6. Say: "Goodbye"
7. System responds: "Thank you for calling. Have a great day!"

### Test 2: Check Call Logs
```bash
# View all calls
curl http://localhost:8000/calls/ | jq '.calls[0]'

# Export to CSV
curl http://localhost:8000/calls/export/csv > calls.csv
open calls.csv
```

### Test 3: Create Custom Flow
```bash
# Create a new flow via API
curl -X POST http://localhost:8000/flows/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Custom Flow",
    "description": "A test flow",
    "definition": {
      "nodes": [
        {
          "id": "start_1",
          "type": "start",
          "data": {"greeting": "Welcome to my custom flow!"},
          "next": ["end_1"]
        },
        {
          "id": "end_1",
          "type": "end",
          "data": {"message": "Goodbye!"}
        }
      ]
    }
  }'
```

---

## 🐛 Troubleshooting

### Issue: "Call connects but no audio"
**Solution:**
1. Check ngrok is running: `curl https://your-url.ngrok.io/health`
2. Verify Twilio webhook URL is correct
3. Check backend logs for errors
4. Ensure all API keys are valid

### Issue: "Database connection failed"
**Solution:**
```bash
# Check Docker containers
docker-compose ps

# Restart if needed
docker-compose restart postgres

# Test connection
docker-compose exec postgres psql -U b2t_user -d b2t_platform -c "SELECT 1;"
```

### Issue: "STT/NLU/TTS errors"
**Solution:**
1. Verify API keys in `.env`
2. Check API quotas/rate limits
3. Test each service individually:
```python
# Test in Python REPL
from app.services.stt import get_stt
from app.services.nlu import get_nlu
from app.services.tts import get_tts

# These should not raise exceptions
```

### Issue: "Webhook timeout"
**Solution:**
- Ensure all operations complete within 10 seconds
- Check network latency to API services
- Monitor backend logs for slow operations

---

## 💰 Cost Estimates

### Development/Testing (10-20 calls/day)
- Twilio: ~$1/month (number rental)
- OpenAI Whisper: ~$0.50/month
- Claude API: ~$1/month
- ElevenLabs: Free tier (10K chars/month)
- **Total**: ~$2-3/month

### Production (1000 calls/day, avg 3 min)
- Twilio: ~$600/month
- OpenAI Whisper: ~$180/month
- Claude API: ~$150/month
- ElevenLabs: ~$330/month
- Infrastructure: ~$50/month (local) or ~$400/month (Azure)
- **Total**: ~$1,310-1,660/month

---

## 📚 Next Steps

### Immediate
1. ✅ Test basic call flow
2. ✅ Review call logs and transcripts
3. ✅ Experiment with different flows

### Short-term
1. Build visual flow designer (frontend)
2. Add advanced node types (API Call, Database, Transfer)
3. Implement custom NLU training

### Long-term
1. Deploy to Azure Container Apps
2. Add multi-language support
3. Build analytics dashboard
4. Implement A/B testing for flows

---

## 🤝 Support

### Documentation
- Backend API Docs: http://localhost:8000/docs
- Backend README: `backend/README.md`
- Frontend README: `frontend/README.md`

### Common Commands

**Backend:**
```bash
# Start services
docker-compose up -d

# Run backend
source venv/bin/activate
uvicorn app.main:app --reload

# Run migrations
alembic upgrade head

# Seed data
python -m app.utils.seed_data
```

**Frontend:**
```bash
# Install
npm install

# Run dev server
npm run dev

# Build for production
npm run build
```

**Testing:**
```bash
# Health check
curl http://localhost:8000/health

# List flows
curl http://localhost:8000/flows/

# List calls
curl http://localhost:8000/calls/
```

---

## ✅ Success Checklist

- [ ] Docker containers running (postgres, redis)
- [ ] Backend starts without errors
- [ ] Can access http://localhost:8000/docs
- [ ] ngrok exposes backend to internet
- [ ] Twilio webhook configured
- [ ] Flow assigned to phone number
- [ ] Flow published
- [ ] Test call works end-to-end
- [ ] Call appears in logs
- [ ] Frontend dashboard loads

**If all checked, you're ready to go!** 🎉

---

Built with ❤️ using Claude Code
