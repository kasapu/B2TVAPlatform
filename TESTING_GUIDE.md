# B2T Voice Platform - Testing Guide

Complete guide to test your voice platform with a real phone call.

## 📋 Pre-Test Checklist

Before we start, make sure you have:
- [ ] Twilio account with:
  - Account SID
  - Auth Token
  - Active phone number (purchased)
- [ ] OpenAI API key
- [ ] Anthropic (Claude) API key
- [ ] ElevenLabs API key
- [ ] Docker installed and running
- [ ] Python 3.11+ installed
- [ ] Phone to make test calls

---

## 🚀 Step-by-Step Testing

### Step 1: Verify API Keys

First, let's make sure you have all the API keys ready.

**Check your keys:**
```bash
# Twilio
echo "Account SID: AC..."
echo "Auth Token: ..."
echo "Phone Number: +1..."

# OpenAI
echo "OpenAI Key: sk-..."

# Anthropic
echo "Anthropic Key: sk-ant-..."

# ElevenLabs
echo "ElevenLabs Key: ..."
```

If you're missing any:
- **Twilio**: https://console.twilio.com/ → Get Account SID, Auth Token, buy a number
- **OpenAI**: https://platform.openai.com/api-keys
- **Anthropic**: https://console.anthropic.com/settings/keys
- **ElevenLabs**: https://elevenlabs.io/app/settings/api-keys

---

### Step 2: Configure Backend Environment

```bash
cd ~/B2TVAPlatform/backend

# Create .env from example
cp .env.example .env

# Open editor
nano .env
```

**Edit these lines with YOUR actual keys:**
```env
# Replace these with YOUR keys:
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
ELEVENLABS_API_KEY=xxxxxxxxxxxxx
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=xxxxxxxxxxxxx
TWILIO_PHONE_NUMBER=+15551234567

# Keep these defaults for now:
DATABASE_URL=postgresql+asyncpg://b2t_user:b2t_password@localhost:5432/b2t_platform
REDIS_URL=redis://localhost:6379/0
WEBHOOK_BASE_URL=http://localhost:8000
APP_ENV=development
DEBUG=true
CORS_ORIGINS=http://localhost:3000
```

Save and exit (Ctrl+X, then Y, then Enter in nano).

---

### Step 3: Start Database Infrastructure

```bash
# Make sure you're in the backend directory
cd ~/B2TVAPlatform/backend

# Start PostgreSQL and Redis
docker-compose up -d

# Wait a few seconds, then check status
docker-compose ps
```

**Expected output:**
```
NAME                STATUS              PORTS
b2t-postgres        Up X seconds (healthy)    0.0.0.0:5432->5432/tcp
b2t-redis           Up X seconds (healthy)    0.0.0.0:6379->6379/tcp
```

If not healthy, wait 10 seconds and check again. If still failing:
```bash
# Check logs
docker-compose logs postgres
docker-compose logs redis

# Restart
docker-compose restart
```

---

### Step 4: Install Python Dependencies

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On Windows: venv\Scripts\activate

# You should see (venv) in your prompt

# Install dependencies (this takes 2-3 minutes)
pip install -r requirements.txt
```

**Wait for installation to complete.** You should see:
```
Successfully installed fastapi-0.109.0 ... (many packages)
```

---

### Step 5: Initialize Database

```bash
# Run migrations
alembic upgrade head
```

**Expected output:**
```
INFO  [alembic.runtime.migration] Running upgrade -> xxxxx, initial migration
```

```bash
# Seed sample flows
python -m app.utils.seed_data
```

**Expected output:**
```
INFO     Starting database seeding
INFO     Created flow name=Simple Greeting Flow
INFO     Created flow name=Customer Support Flow
INFO     Created flow name=Appointment Scheduling Flow
INFO     Created intent name=greeting
INFO     Created intent name=goodbye
...
INFO     Database seeding completed successfully
```

---

### Step 6: Start Backend Server

```bash
# Start the API (keep this terminal open)
uvicorn app.main:app --reload --port 8000
```

**Expected output:**
```
INFO:     Will watch for changes in these directories: ['/home/kranti/B2TVAPlatform/backend']
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [xxxxx] using StatReload
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO     Starting B2T Voice Platform env=development
INFO     Database initialized
INFO:     Application startup complete.
```

**Test the API** (in a NEW terminal):
```bash
# Health check
curl http://localhost:8000/health

# Expected:
# {"status":"healthy","app":"B2T Voice Platform","version":"1.0.0","environment":"development"}

# List flows
curl http://localhost:8000/flows/ | jq '.flows[].name'

# Expected:
# "Simple Greeting Flow"
# "Customer Support Flow"
# "Appointment Scheduling Flow"
```

**✅ If you see this, the backend is working!**

---

### Step 7: Expose Backend with ngrok

**In a NEW terminal** (keep backend running):

```bash
# Start ngrok
ngrok http 8000
```

**Expected output:**
```
Session Status                online
Account                       Your Name (Plan: Free)
Version                       3.x.x
Region                        United States (us)
Latency                       -
Web Interface                 http://127.0.0.1:4040
Forwarding                    https://abc123xyz.ngrok.io -> http://localhost:8000
```

**COPY the HTTPS URL** (e.g., `https://abc123xyz.ngrok.io`)

**Important:** This URL changes every time you restart ngrok (unless you have a paid plan).

**Test the ngrok URL:**
```bash
# In another terminal
curl https://abc123xyz.ngrok.io/health

# Should return the same health check response
```

---

### Step 8: Update Backend with ngrok URL

**Edit backend .env again:**
```bash
cd ~/B2TVAPlatform/backend
nano .env
```

**Change this line:**
```env
# Before:
WEBHOOK_BASE_URL=http://localhost:8000

# After (use YOUR ngrok URL):
WEBHOOK_BASE_URL=https://abc123xyz.ngrok.io
```

Save and exit.

**Restart the backend** (go to backend terminal, press Ctrl+C, then):
```bash
uvicorn app.main:app --reload --port 8000
```

---

### Step 9: Configure Twilio Webhooks

1. **Open Twilio Console:** https://console.twilio.com/
2. **Go to Phone Numbers:**
   - Click "Manage" → "Active Numbers"
   - Click on your phone number

3. **Configure Voice Webhooks:**

   Scroll to **"Voice Configuration"** section:

   **A Call Comes In:**
   - Method: `Webhook`
   - URL: `https://YOUR-NGROK-URL.ngrok.io/webhooks/twilio/incoming`
   - HTTP: `POST`

   **Status Callback URL:** (optional but recommended)
   - URL: `https://YOUR-NGROK-URL.ngrok.io/webhooks/twilio/status`
   - HTTP: `POST`

4. **Click "Save Configuration"** at the bottom

**Test webhook accessibility:**
```bash
curl https://YOUR-NGROK-URL.ngrok.io/webhooks/twilio/test

# Expected: {"status":"ok","message":"Twilio webhooks are configured",...}
```

---

### Step 10: Assign Flow to Your Phone Number

```bash
# Get list of flows with IDs
curl http://localhost:8000/flows/ | jq '.flows[] | {id, name}'
```

**Copy the ID of "Simple Greeting Flow"** (looks like: `12345678-abcd-1234-abcd-123456789012`)

**Update flow with your Twilio number:**
```bash
# Replace FLOW_ID and PHONE_NUMBER with yours
curl -X PUT http://localhost:8000/flows/FLOW_ID \
  -H "Content-Type: application/json" \
  -d '{
    "phone_numbers": ["+15551234567"]
  }'
```

Example with actual values:
```bash
curl -X PUT http://localhost:8000/flows/a1b2c3d4-e5f6-7890-abcd-ef1234567890 \
  -H "Content-Type: application/json" \
  -d '{
    "phone_numbers": ["+15551234567"]
  }'
```

**Publish the flow:**
```bash
curl -X POST http://localhost:8000/flows/FLOW_ID/publish

# Expected: Flow details with "is_published": true
```

---

### Step 11: Make Your First Test Call! 🎉

**Everything is ready! Now make a test call:**

1. **Call your Twilio number** from your phone
2. **Wait for the greeting**
3. **Have a conversation**

**Expected call flow:**

**System says:**
> "Thank you for calling B2T Platform. How can I help you today?"

**You say:**
> "Hello"

**System says:**
> "Hello! I'm here to assist you. What would you like help with?"

**You say:**
> "I need help"

**System says:**
> "I can help you with various tasks. Just let me know what you need!"

**You say:**
> "Goodbye"

**System says:**
> "Thank you for calling. Have a great day!"

*Call ends*

---

### Step 12: Monitor the Backend Logs

**While the call is happening, watch the backend terminal.** You should see:

```
INFO     Incoming call received call_sid=CAxxxx from_number=+1555... to_number=+1555...
INFO     Session created session_id=uuid call_sid=CAxxxx flow_id=uuid
INFO     Starting flow session_id=uuid flow_name=Simple Greeting Flow
INFO     Executing node session_id=uuid node_id=start_1 node_type=start
INFO     TwiML response generated session_id=uuid action=gather
INFO     Gather callback received call_sid=CAxxxx speech_result=hello confidence=0.95
INFO     Processing user input session_id=uuid user_input=hello
INFO     Processing NLU request session_id=uuid text=hello expected_intents=['greeting','help','goodbye']
INFO     NLU processing completed session_id=uuid intent=greeting confidence=0.98
INFO     Executing node session_id=uuid node_id=response_greeting node_type=response
...
```

**This shows everything working!**

---

### Step 13: View Call Logs

**After the call ends:**

```bash
# List all calls
curl http://localhost:8000/calls/ | jq '.calls[0]'
```

**You should see:**
```json
{
  "id": "uuid",
  "call_sid": "CAxxxx",
  "caller_number": "+15559876543",
  "called_number": "+15551234567",
  "status": "completed",
  "duration_seconds": 45,
  "transcript": [
    {
      "speaker": "system",
      "text": "Thank you for calling B2T Platform. How can I help you today?",
      "timestamp": "2025-..."
    },
    {
      "speaker": "user",
      "text": "hello",
      "timestamp": "2025-..."
    },
    ...
  ],
  "nlu_results": [
    {
      "intent": "greeting",
      "confidence": 0.98,
      "entities": {},
      "timestamp": "2025-..."
    }
  ]
}
```

**Get detailed call info:**
```bash
# Copy call ID from above, then:
curl http://localhost:8000/calls/CALL_ID | jq
```

**Export to CSV:**
```bash
curl http://localhost:8000/calls/export/csv > my_calls.csv
open my_calls.csv  # Or: cat my_calls.csv
```

---

### Step 14: View in Frontend Dashboard (Optional)

```bash
# In a NEW terminal
cd ~/B2TVAPlatform/frontend

# Install dependencies (first time only)
npm install

# Start frontend
npm run dev
```

**Open browser:** http://localhost:3000

You should see:
- **Total Calls**: 1
- **Recent Calls**: Your test call listed
- **Active Flows**: Simple Greeting Flow
- Call details with status badge

---

## ✅ Success Criteria

Your test is successful if:
- ✅ Call connects and you hear the greeting
- ✅ System transcribes your speech
- ✅ System understands your intent (greeting, help, goodbye)
- ✅ System responds with natural voice
- ✅ Call appears in logs with full transcript
- ✅ Backend logs show all processing steps
- ✅ Dashboard shows call statistics

---

## 🎯 Test Scenarios

### Scenario 1: Full Conversation
```
System: "Thank you for calling..."
You: "Hello"
System: "Hello! I'm here to assist you..."
You: "I need help"
System: "I can help you with various tasks..."
You: "Goodbye"
System: "Thank you for calling. Have a great day!"
```

### Scenario 2: Test Intent Recognition
```
System: "Thank you for calling..."
You: "Hi there"  (should recognize as 'greeting')
System: "Hello! I'm here to assist you..."
You: "Can you help me?"  (should recognize as 'help')
System: "I can help you..."
```

### Scenario 3: Test No Match
```
System: "Thank you for calling..."
You: "Blah blah blah random words"
System: "I'm sorry, I didn't quite understand that. Could you please rephrase?"
```

---

## 🐛 Troubleshooting

### Issue: "Call connects but I hear nothing"

**Check:**
1. Backend logs for errors
2. Twilio webhook URL is correct (with ngrok URL)
3. ngrok is running

**Debug:**
```bash
# Test webhook manually
curl -X POST https://YOUR-NGROK-URL.ngrok.io/webhooks/twilio/incoming \
  -d "CallSid=TEST123" \
  -d "From=+15559876543" \
  -d "To=+15551234567" \
  -d "CallStatus=ringing"

# Should return TwiML XML
```

### Issue: "Speech not transcribed"

**Possible causes:**
- Invalid OpenAI API key
- No API credits
- Audio format issue

**Check:**
```bash
# In backend directory
python3 << 'EOF'
from app.services.stt import get_stt
import asyncio

async def test():
    stt = get_stt()
    print("STT service initialized successfully")

asyncio.run(test())
EOF
```

### Issue: "NLU not working"

**Check:**
```bash
# Test Claude API key
python3 << 'EOF'
from app.services.nlu import get_nlu
import asyncio

async def test():
    nlu = get_nlu()
    result = await nlu.understand("hello", "test-session", {})
    print(f"Intent: {result.intent}, Confidence: {result.confidence}")

asyncio.run(test())
EOF
```

### Issue: "TTS not working"

**Check:**
```bash
# Test ElevenLabs API key
python3 << 'EOF'
from app.services.tts import get_tts
import asyncio

async def test():
    tts = get_tts()
    audio = await tts.synthesize("Hello world")
    print(f"Generated {len(audio)} bytes of audio")

asyncio.run(test())
EOF
```

### Issue: "Flow not found for phone number"

**Fix:**
```bash
# Verify flow has your phone number
curl http://localhost:8000/flows/ | jq '.flows[] | {name, phone_numbers}'

# Re-assign if needed
curl -X PUT http://localhost:8000/flows/FLOW_ID \
  -H "Content-Type: application/json" \
  -d '{"phone_numbers": ["+15551234567"]}'

# Publish again
curl -X POST http://localhost:8000/flows/FLOW_ID/publish
```

### Issue: "Database errors"

**Fix:**
```bash
# Restart database
docker-compose restart postgres

# Check connection
docker-compose exec postgres psql -U b2t_user -d b2t_platform -c "SELECT COUNT(*) FROM flows;"
```

---

## 📊 Verification Commands

**Quick health check:**
```bash
# All should return OK
curl http://localhost:8000/health
curl https://YOUR-NGROK-URL.ngrok.io/health
curl http://localhost:8000/webhooks/twilio/test

# Check services
docker-compose ps
docker-compose logs postgres | tail -20
docker-compose logs redis | tail -20
```

**Check call was logged:**
```bash
# Should show your test call
curl http://localhost:8000/calls/ | jq '.total'
curl http://localhost:8000/calls/stats/summary | jq
```

---

## 🎉 Next Steps After Successful Test

Once your test call works:

1. **Try different flows:**
   - Customer Support Flow
   - Appointment Scheduling Flow

2. **Test edge cases:**
   - Silence/timeout
   - Background noise
   - Multiple intents in one sentence

3. **Create custom flows:**
   ```bash
   curl -X POST http://localhost:8000/flows/ \
     -H "Content-Type: application/json" \
     -d @custom_flow.json
   ```

4. **Monitor performance:**
   - Check response times in logs
   - Review NLU confidence scores
   - Test different voices

5. **Build visual flow designer** (frontend)

6. **Add advanced features:**
   - API integrations
   - Database lookups
   - Call transfers

---

## 📝 Test Call Checklist

- [ ] Docker containers running
- [ ] Backend server running (port 8000)
- [ ] ngrok exposing backend
- [ ] .env configured with all API keys
- [ ] Database initialized and seeded
- [ ] Twilio webhook configured
- [ ] Flow assigned to phone number
- [ ] Flow published
- [ ] Test call made
- [ ] Greeting heard
- [ ] Speech transcribed
- [ ] Intent recognized
- [ ] Response generated
- [ ] Call logged in database
- [ ] Transcript visible in API
- [ ] Dashboard shows call (if frontend running)

---

## 💡 Pro Tips

1. **Keep terminals organized:**
   - Terminal 1: Backend (uvicorn)
   - Terminal 2: ngrok
   - Terminal 3: Testing/commands
   - Terminal 4: Frontend (optional)

2. **Watch logs in real-time:**
   ```bash
   # Backend logs
   tail -f backend/logs/app.log  # if logging to file

   # Or just watch the uvicorn terminal
   ```

3. **Test webhooks without calling:**
   ```bash
   # Simulate incoming call
   curl -X POST http://localhost:8000/webhooks/twilio/incoming \
     -d "CallSid=TEST$(date +%s)" \
     -d "From=+15559876543" \
     -d "To=$TWILIO_PHONE_NUMBER" \
     -d "CallStatus=ringing"
   ```

4. **Quick restart:**
   ```bash
   # If you make code changes
   # Backend restarts automatically with --reload
   # Just refresh to see changes
   ```

---

**Ready to test?** Start from Step 1 and follow along! 🚀

Let me know if you hit any issues - I'm here to help debug!
