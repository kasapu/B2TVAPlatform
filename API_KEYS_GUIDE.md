# B2T Voice Platform - API Keys Guide

Complete guide to obtaining all required API keys for the B2T Voice Platform.

## 📋 What You'll Need

You need API keys from 4 services:
1. **Twilio** - Phone calls (Account SID, Auth Token, Phone Number)
2. **OpenAI** - Speech-to-Text with Whisper
3. **Anthropic** - Natural Language Understanding with Claude
4. **ElevenLabs** - Text-to-Speech with natural voices

**Estimated total cost for testing:** $0-5 (most have free trials!)

---

## 🔵 1. Twilio - Phone Call Infrastructure

**What it does:** Receives incoming calls, handles audio, sends you call events

**Cost:**
- Phone number: $1/month
- Incoming calls: ~$0.0085/minute
- **Free trial:** $15 credit (enough for ~100 test calls!)

### Step-by-Step:

#### 1.1 Create Account

1. Go to: **https://www.twilio.com/try-twilio**
2. Click **"Start for free"** or **"Sign up"**
3. Fill in:
   - Email
   - Password
   - First Name
   - Last Name
4. Click **"Continue"**
5. Verify your email (check inbox)
6. Verify your phone number (they'll send you an SMS code)

#### 1.2 Complete Setup

1. After verification, you'll see a welcome screen
2. Select **"Voice & Video"** as your product interest
3. Choose **"With code"** (not no-code)
4. Select **"Python"** as your language
5. Click **"Continue"**

#### 1.3 Get Your Account SID and Auth Token

1. You should now see your **Twilio Console Dashboard**
2. Look for the **"Account Info"** section (usually on the right side)
3. You'll see:
   ```
   Account SID: ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   Auth Token: [hidden] (click eye icon to reveal)
   ```
4. **Copy both** - you'll need these!

**Where to find it later:**
- Dashboard: https://console.twilio.com/
- Or: Console → Settings → General

#### 1.4 Get a Phone Number

1. In the Twilio Console, go to:
   - **Phone Numbers** → **Manage** → **Buy a number**
   - Or direct link: https://console.twilio.com/us1/develop/phone-numbers/manage/search

2. Select your country (e.g., United States)

3. Under **Capabilities**, make sure **"Voice"** is checked

4. Click **"Search"**

5. You'll see available numbers. Pick one you like:
   ```
   +1 (555) 123-4567    $1.00/month
   [Buy]
   ```

6. Click **"Buy"** on any number

7. Confirm the purchase (uses your trial credit)

8. **Copy your phone number** (e.g., `+15551234567`)

**Your Twilio credentials are now ready!**

```env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+15551234567
```

---

## 🟢 2. OpenAI - Speech-to-Text (Whisper)

**What it does:** Converts your voice to text (transcription)

**Cost:**
- $0.006 per minute of audio
- **No free tier, but very cheap** (~$0.02 per test call)
- You need to add a payment method (minimum ~$5)

### Step-by-Step:

#### 2.1 Create Account

1. Go to: **https://platform.openai.com/signup**
2. Sign up with:
   - Email + Password, OR
   - Google account, OR
   - Microsoft account
3. Verify your email if needed
4. Verify your phone number (SMS code)

#### 2.2 Add Payment Method

1. After signup, go to: **https://platform.openai.com/settings/organization/billing/overview**
2. Click **"Add payment method"**
3. Enter your credit/debit card details
4. Add initial credit (minimum $5 recommended for testing)

**Note:** OpenAI charges pay-as-you-go. You won't be charged unless you use it.

#### 2.3 Create API Key

1. Go to: **https://platform.openai.com/api-keys**
2. Click **"+ Create new secret key"**
3. Give it a name (e.g., "B2T Voice Platform")
4. Select permissions: **"All"** (or just "Model capabilities")
5. Click **"Create secret key"**
6. **COPY THE KEY IMMEDIATELY** - you won't be able to see it again!
   ```
   sk-proj-abc123...xyz789
   ```

7. Save it in a secure place

**Your OpenAI key is ready!**

```env
OPENAI_API_KEY=sk-proj-abc123def456ghi789...
```

**Important:**
- Keep this key secret!
- Don't commit it to git
- If you lose it, create a new one (can't retrieve old ones)

---

## 🟣 3. Anthropic - Claude AI (NLU)

**What it does:** Understands what the caller wants (intent classification)

**Cost:**
- Claude Sonnet: ~$3 per million input tokens
- **Free trial:** $5 credit (enough for 1000+ test calls!)

### Step-by-Step:

#### 3.1 Create Account

1. Go to: **https://console.anthropic.com/**
2. Click **"Sign up"** or **"Get started"**
3. Sign up with:
   - Email + Password, OR
   - Google account
4. Verify your email (check inbox)

#### 3.2 Verify & Get Free Credits

1. After email verification, log in
2. You might be prompted to verify your phone number (SMS)
3. **New accounts get $5 free credits** - perfect for testing!

#### 3.3 Create API Key

1. Go to: **https://console.anthropic.com/settings/keys**
2. Click **"Create Key"** or **"+ Create API Key"**
3. Give it a name (e.g., "B2T Voice Platform")
4. Click **"Create Key"**
5. **COPY THE KEY IMMEDIATELY** - you won't see it again!
   ```
   sk-ant-api03-abc123...xyz789
   ```

6. Save it securely

**Your Anthropic key is ready!**

```env
ANTHROPIC_API_KEY=sk-ant-api03-abc123def456ghi789...
```

**Check your credits:**
- Go to: https://console.anthropic.com/settings/billing
- You should see ~$5 in credits

---

## 🔴 4. ElevenLabs - Text-to-Speech

**What it does:** Converts text responses to natural-sounding voice

**Cost:**
- Free tier: 10,000 characters/month (plenty for testing!)
- Paid: $5/month for 30,000 characters

### Step-by-Step:

#### 4.1 Create Account

1. Go to: **https://elevenlabs.io/**
2. Click **"Get Started Free"** or **"Sign up"**
3. Sign up with:
   - Email + Password, OR
   - Google account
4. Verify your email if prompted

#### 4.2 Get Your API Key

1. After signup, you'll be in the ElevenLabs app
2. Click on your **profile icon** (top right)
3. Select **"Profile + API key"** or just **"API key"**
   - Or go directly to: https://elevenlabs.io/app/settings/api-keys

4. You'll see your API key:
   ```
   abc123def456ghi789...
   ```

5. Click the **copy icon** to copy it

**Your ElevenLabs key is ready!**

```env
ELEVENLABS_API_KEY=abc123def456ghi789...
```

#### 4.3 Choose a Voice (Optional)

1. Go to: https://elevenlabs.io/app/voice-library
2. Browse available voices
3. Click any voice to hear a sample
4. Find one you like for your platform

**Default voice ID (Rachel - conversational):**
```env
ELEVENLABS_DEFAULT_VOICE_ID=21m00Tcm4TlvDq8ikWAM
```

You can change this later in your `.env` file.

**Check your quota:**
- Free tier: 10,000 characters/month
- Each response uses ~50-200 characters
- Enough for 50-200 test calls!

---

## ✅ All Keys Complete!

Now you should have all 4 sets of credentials:

```env
# Twilio
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+15551234567

# OpenAI
OPENAI_API_KEY=sk-proj-abc123def456ghi789...

# Anthropic (Claude)
ANTHROPIC_API_KEY=sk-ant-api03-abc123def456ghi789...

# ElevenLabs
ELEVENLABS_API_KEY=abc123def456ghi789...
ELEVENLABS_DEFAULT_VOICE_ID=21m00Tcm4TlvDq8ikWAM
```

---

## 📝 Add Keys to Your Project

### Option 1: Manual Edit

```bash
cd ~/B2TVAPlatform/backend

# Open .env file
nano .env

# Paste all your keys, then save (Ctrl+X, Y, Enter)
```

### Option 2: Quick Script

```bash
cd ~/B2TVAPlatform/backend

# Make sure .env exists
cp .env.example .env

# Set your keys (replace with actual values)
sed -i 's/your_openai_key_here/sk-proj-abc123.../' .env
sed -i 's/your_anthropic_key_here/sk-ant-api03-abc123.../' .env
sed -i 's/your_elevenlabs_key_here/abc123.../' .env
sed -i 's/your_twilio_sid/AC123.../' .env
sed -i 's/your_twilio_token/auth_token_here/' .env
sed -i 's/+1234567890/+15551234567/' .env
```

### Verify Configuration

```bash
# Check your .env file has all keys set
cd backend
grep -E "OPENAI_API_KEY|ANTHROPIC_API_KEY|ELEVENLABS_API_KEY|TWILIO_ACCOUNT_SID" .env

# Should show your actual keys (not "your_xxx_here")
```

---

## 🔒 Security Best Practices

### DO:
- ✅ Keep `.env` file local (already in `.gitignore`)
- ✅ Use different keys for development and production
- ✅ Rotate keys periodically
- ✅ Set usage limits in each platform

### DON'T:
- ❌ Commit `.env` to git
- ❌ Share keys publicly
- ❌ Use production keys for testing
- ❌ Store keys in code files

### Set Usage Limits (Recommended):

**OpenAI:**
1. Go to: https://platform.openai.com/settings/organization/billing/limits
2. Set monthly budget limit (e.g., $10)

**Anthropic:**
1. Go to: https://console.anthropic.com/settings/billing
2. Check usage regularly (free $5 credit)

**ElevenLabs:**
- Free tier auto-limits at 10,000 characters/month
- No credit card required for free tier

**Twilio:**
1. Go to: https://console.twilio.com/us1/billing/limits
2. Set spending limits if desired

---

## 💰 Cost Estimates for Testing

### Per Test Call (3 minutes, ~5 exchanges):
- **Twilio**: $0.03 (1 minute incoming + number rental)
- **OpenAI Whisper**: $0.02 (3 minutes of speech)
- **Claude API**: $0.01 (5 NLU requests)
- **ElevenLabs**: $0.00 (free tier)

**Total per call: ~$0.06**

### 50 Test Calls:
- **Total cost**: ~$3-5
- **Uses**:
  - Twilio: $1.50
  - OpenAI: $1.00
  - Claude: $0.50 (still within free $5)
  - ElevenLabs: $0 (still within free 10K chars)

**With free credits:**
- Twilio: $15 free → covers ~300 calls
- Claude: $5 free → covers ~500 calls
- ElevenLabs: Free tier → covers ~50-100 calls
- **You can test for FREE!** 🎉

---

## 🧪 Test Your Keys

Before using them in the platform, test each key works:

### Test OpenAI Key

```bash
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer sk-proj-YOUR_KEY_HERE" | jq .data[0].id

# Should return: "whisper-1" or another model name
```

### Test Anthropic Key

```bash
curl https://api.anthropic.com/v1/messages \
  -H "x-api-key: sk-ant-YOUR_KEY_HERE" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{
    "model": "claude-3-5-sonnet-20241022",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "Hello"}]
  }' | jq .content[0].text

# Should return: "Hello! How can I assist you today?" or similar
```

### Test ElevenLabs Key

```bash
curl https://api.elevenlabs.io/v1/voices \
  -H "xi-api-key: YOUR_ELEVENLABS_KEY_HERE" | jq .voices[0].name

# Should return: A voice name like "Rachel" or "Adam"
```

### Test Twilio Credentials

```bash
curl -X GET "https://api.twilio.com/2010-04-01/Accounts/YOUR_ACCOUNT_SID.json" \
  -u "YOUR_ACCOUNT_SID:YOUR_AUTH_TOKEN" | jq .friendly_name

# Should return: Your Twilio account name
```

**All tests pass?** You're ready to go! 🚀

---

## 🆘 Troubleshooting

### "Invalid API Key" Errors

**OpenAI:**
- Make sure key starts with `sk-proj-` (new format) or `sk-` (old format)
- Check you added payment method
- Verify account is active

**Anthropic:**
- Make sure key starts with `sk-ant-`
- Check you verified your email
- Verify you have credits (check billing page)

**ElevenLabs:**
- Make sure you copied the full key
- Check you're on a valid plan (free tier is fine)

**Twilio:**
- Account SID should start with `AC`
- Auth Token should be 32 characters
- Phone number should be E.164 format: `+1234567890`

### "Insufficient Quota" Errors

**OpenAI:**
- Add more credits: https://platform.openai.com/settings/organization/billing/overview

**Anthropic:**
- Check usage: https://console.anthropic.com/settings/billing
- Free credits used up? Add payment method

**ElevenLabs:**
- Check character usage: https://elevenlabs.io/app/settings/billing
- Upgrade to paid plan if needed ($5/month)

### Keys Not Working in App

1. **Check .env file syntax:**
   ```bash
   cat backend/.env | grep API_KEY
   # Should NOT have quotes around values
   # Correct: OPENAI_API_KEY=sk-proj-abc123
   # Wrong: OPENAI_API_KEY="sk-proj-abc123"
   ```

2. **Restart backend** after editing .env:
   ```bash
   # Press Ctrl+C in backend terminal
   uvicorn app.main:app --reload
   ```

3. **Check for typos:**
   - No extra spaces
   - No quotes
   - Full key copied

---

## 📚 Official Documentation

- **Twilio**: https://www.twilio.com/docs/usage/api
- **OpenAI**: https://platform.openai.com/docs/api-reference
- **Anthropic**: https://docs.anthropic.com/
- **ElevenLabs**: https://elevenlabs.io/docs/api-reference

---

## ✅ Checklist

- [ ] Twilio account created
- [ ] Twilio phone number purchased
- [ ] Twilio Account SID copied
- [ ] Twilio Auth Token copied
- [ ] OpenAI account created
- [ ] OpenAI payment added
- [ ] OpenAI API key created
- [ ] Anthropic account created
- [ ] Anthropic API key created
- [ ] ElevenLabs account created
- [ ] ElevenLabs API key copied
- [ ] All keys tested individually
- [ ] All keys added to backend/.env
- [ ] Usage limits set (optional but recommended)

**All done?** → Return to **TESTING_GUIDE.md Step 3** to continue! 🎉

---

## 🎁 Bonus: Free Alternatives

If you want to test with completely free options:

**For TTS (instead of ElevenLabs):**
- Use Twilio's built-in `<Say>` verb (already in code as fallback)
- Quality is lower but completely free

**For STT (instead of OpenAI):**
- Use Twilio's built-in speech recognition (pass-through mode)
- Less accurate but works for testing

**For NLU (instead of Claude):**
- Use simple keyword matching (would need code changes)
- Not recommended - Claude is the intelligence!

The platform is designed to use the best services, but fallbacks exist for testing! 💡
