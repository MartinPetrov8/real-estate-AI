# VoiceAI — User Stories (MVP)

## STORY-001: Inbound Call Handling
As a **business owner**, I want the AI to answer my phone when I can't, so that I never miss a customer call.
### ACCEPTANCE:
- [ ] AI picks up within 3 rings
- [ ] Greets caller with configurable business greeting in Bulgarian
- [ ] Understands caller's intent (book appointment, leave message, ask question)
- [ ] Routes to appropriate flow based on intent

## STORY-002: Appointment Booking
As a **caller**, I want to book an appointment by speaking naturally in Bulgarian, so that I don't have to wait for a human.
### ACCEPTANCE:
- [ ] AI offers available time slots from calendar
- [ ] Confirms date, time, and service type with caller
- [ ] Books appointment in connected calendar (Google Calendar)
- [ ] Sends confirmation (reads back details)

## STORY-003: Message Taking
As a **caller**, I want to leave a message when the service I need isn't available by AI, so that the business can call me back.
### ACCEPTANCE:
- [ ] AI records caller's name, phone, and message
- [ ] Transcribes message to text
- [ ] Stores in dashboard for business owner
- [ ] Business owner gets notification (email or Telegram)

## STORY-004: FAQ Responses
As a **caller**, I want to ask about business hours, location, services, and prices, so that I get instant answers.
### ACCEPTANCE:
- [ ] Business owner configures FAQ knowledge base via dashboard
- [ ] AI answers questions from knowledge base in natural Bulgarian
- [ ] Falls back to message-taking if question not in knowledge base

## STORY-005: Business Dashboard
As a **business owner**, I want to see all calls, messages, and bookings in one place, so that I stay on top of my business.
### ACCEPTANCE:
- [ ] Web dashboard with call log (time, duration, outcome)
- [ ] Message inbox with transcriptions
- [ ] Appointment list synced with calendar
- [ ] Basic analytics (calls/day, peak hours, missed vs handled)

## STORY-006: Business Onboarding
As a **business owner**, I want to set up my AI assistant in under 30 minutes, so that I can start using it quickly.
### ACCEPTANCE:
- [ ] Web form: business name, hours, services, greeting
- [ ] Upload FAQ content or enter manually
- [ ] Connect Google Calendar
- [ ] Get a phone number assigned
- [ ] Test call works

## STORY-007: Natural Bulgarian Voice
As a **caller**, I want the AI to speak natural-sounding Bulgarian, so that the experience feels professional, not robotic.
### ACCEPTANCE:
- [ ] TTS output passes "naturalness" blind test (7/10 native speakers rate as natural)
- [ ] Proper Bulgarian intonation and stress patterns
- [ ] Handles Bulgarian names, addresses, and numbers correctly

## STORY-008: Conversation Context
As a **caller**, I want the AI to understand context during our conversation, so that I don't have to repeat myself.
### ACCEPTANCE:
- [ ] AI maintains context within a single call
- [ ] Handles corrections ("No, I said Tuesday, not Thursday")
- [ ] Handles multi-turn booking ("What about the afternoon?" after morning is full)
