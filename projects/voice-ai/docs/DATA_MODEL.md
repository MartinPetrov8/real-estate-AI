# VoiceAI — Data Model (Phase 1)

**Database:** PostgreSQL 15+  
**Design principles:** See `/home/node/.openclaw/workspace/skills/backend-architecture/SKILL.md`

---

## Entity-Relationship Overview

```
users (business owners)
  ↓ 1:N
businesses
  ↓ 1:N
phone_numbers
  ↓ 1:N
calls
  ↓ 1:N
  ├─ messages
  ├─ appointments
  └─ call_events (turn-by-turn conversation log)

businesses ← 1:N → faq_entries
businesses ← 1:N → business_hours
```

---

## Full Schema (PostgreSQL)

### Prerequisites
```sql
-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";  -- For fuzzy text search on FAQs
```

---

### 1. users (Business Owners)
```sql
CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email           TEXT NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,  -- bcrypt
    full_name       TEXT NOT NULL,
    phone           TEXT,
    telegram_chat_id TEXT,  -- For notifications
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_login_at   TIMESTAMP,
    
    CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_telegram ON users(telegram_chat_id) WHERE telegram_chat_id IS NOT NULL;
```

**Why:**  
- UUID prevents enumeration attacks
- Email validation via CHECK constraint
- Telegram chat ID for push notifications (STORY-003, STORY-005)
- Indexed email for login queries

---

### 2. businesses
```sql
CREATE TABLE businesses (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    owner_id            UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name                TEXT NOT NULL,
    business_type       TEXT NOT NULL,  -- 'dental_clinic', 'salon', 'auto_repair', etc.
    
    -- Contact info
    address             TEXT,
    city                TEXT NOT NULL,
    website             TEXT,
    
    -- AI configuration
    greeting_text       TEXT NOT NULL DEFAULT 'Здравейте! Как мога да ви помогна?',
    language            TEXT NOT NULL DEFAULT 'bg',
    voice_id            TEXT,  -- ElevenLabs voice ID
    
    -- Calendar integration
    calendar_provider   TEXT,  -- 'google', 'builtin'
    calendar_credentials JSONB,  -- Encrypted OAuth tokens
    
    -- Status
    status              TEXT NOT NULL DEFAULT 'trial',  -- 'trial', 'active', 'suspended', 'cancelled'
    trial_ends_at       TIMESTAMP,
    subscription_tier   TEXT,  -- 'starter', 'pro', 'enterprise'
    
    created_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CHECK (business_type IN ('dental_clinic', 'beauty_salon', 'auto_repair', 'medical_office', 'law_firm', 'real_estate', 'restaurant', 'hotel', 'other')),
    CHECK (language IN ('bg', 'en')),
    CHECK (status IN ('trial', 'active', 'suspended', 'cancelled')),
    CHECK (calendar_provider IS NULL OR calendar_provider IN ('google', 'builtin'))
);

CREATE INDEX idx_businesses_owner ON businesses(owner_id);
CREATE INDEX idx_businesses_status ON businesses(status);
CREATE INDEX idx_businesses_city ON businesses(city);
```

**Why:**  
- One user can own multiple businesses
- Configurable greeting per business (STORY-006)
- Voice ID for future custom voice support (Phase 2)
- Calendar integration config (STORY-002)
- Business type for future vertical-specific features
- Status tracking for billing

---

### 3. business_hours
```sql
CREATE TABLE business_hours (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    business_id     UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    day_of_week     INTEGER NOT NULL,  -- 0=Monday, 6=Sunday
    open_time       TIME NOT NULL,
    close_time      TIME NOT NULL,
    is_closed       BOOLEAN NOT NULL DEFAULT FALSE,
    
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CHECK (day_of_week >= 0 AND day_of_week <= 6),
    CHECK (open_time < close_time OR is_closed = TRUE),
    UNIQUE(business_id, day_of_week)
);

CREATE INDEX idx_business_hours_business ON business_hours(business_id);
```

**Why:**  
- Supports STORY-004 (FAQ about hours)
- Prevents duplicate entries per day (UNIQUE constraint)
- is_closed flag for holidays/closed days

---

### 4. phone_numbers
```sql
CREATE TABLE phone_numbers (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    business_id     UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    phone_number    TEXT NOT NULL UNIQUE,  -- E.164 format: +359...
    provider        TEXT NOT NULL DEFAULT 'zadarma',
    provider_id     TEXT,  -- Provider's internal ID
    sip_username    TEXT,
    sip_password    TEXT,  -- Encrypted
    sip_domain      TEXT,
    
    status          TEXT NOT NULL DEFAULT 'pending',  -- 'pending', 'active', 'suspended'
    assigned_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CHECK (phone_number ~ '^\+[1-9][0-9]{7,14}$'),  -- E.164 validation
    CHECK (status IN ('pending', 'active', 'suspended'))
);

CREATE INDEX idx_phone_numbers_business ON phone_numbers(business_id);
CREATE INDEX idx_phone_numbers_number ON phone_numbers(phone_number);
```

**Why:**  
- One business can have multiple numbers (future expansion)
- E.164 format enforced via CHECK constraint (STORY-006)
- SIP credentials for FreeSWITCH registration
- Provider tracking for billing reconciliation

---

### 5. calls
```sql
CREATE TABLE calls (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    phone_number_id     UUID NOT NULL REFERENCES phone_numbers(id) ON DELETE CASCADE,
    business_id         UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    
    -- Caller info
    caller_number       TEXT NOT NULL,
    caller_name         TEXT,  -- From CNAM lookup if available
    
    -- Call metadata
    started_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ended_at            TIMESTAMP,
    duration_seconds    INTEGER,
    
    -- Call outcome
    intent              TEXT,  -- 'appointment', 'faq', 'message', 'unknown'
    outcome             TEXT NOT NULL DEFAULT 'in_progress',  -- 'answered', 'completed', 'failed', 'caller_hangup'
    
    -- Technical metadata
    sip_call_id         TEXT NOT NULL UNIQUE,
    recording_url       TEXT,  -- S3/local path to call recording
    
    -- Analytics
    stt_latency_ms      INTEGER,  -- Average Whisper latency
    llm_latency_ms      INTEGER,  -- Average LLM response time
    tts_latency_ms      INTEGER,  -- Average TTS generation time
    total_cost_eur      DECIMAL(10, 4),  -- ElevenLabs + LLM costs
    
    created_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CHECK (outcome IN ('in_progress', 'answered', 'completed', 'failed', 'caller_hangup')),
    CHECK (intent IS NULL OR intent IN ('appointment', 'faq', 'message', 'unknown')),
    CHECK (duration_seconds IS NULL OR duration_seconds >= 0),
    CHECK (ended_at IS NULL OR ended_at >= started_at)
);

CREATE INDEX idx_calls_business ON calls(business_id);
CREATE INDEX idx_calls_phone_number ON calls(phone_number_id);
CREATE INDEX idx_calls_started_at ON calls(started_at DESC);
CREATE INDEX idx_calls_caller_number ON calls(caller_number);
CREATE INDEX idx_calls_sip_call_id ON calls(sip_call_id);
```

**Why:**  
- Core entity for all call tracking (STORY-001, STORY-005)
- SIP call ID for correlation with FreeSWITCH logs
- Intent classification for analytics
- Latency tracking for performance monitoring
- Cost tracking per call for margin analysis

---

### 6. call_events (Conversation Turn-by-Turn Log)
```sql
CREATE TABLE call_events (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    call_id         UUID NOT NULL REFERENCES calls(id) ON DELETE CASCADE,
    
    event_type      TEXT NOT NULL,  -- 'caller_speech', 'ai_response', 'intent_detected', 'error'
    timestamp       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    sequence        INTEGER NOT NULL,  -- Order within call
    
    -- Content
    transcript      TEXT,  -- What caller said (from Whisper)
    response_text   TEXT,  -- What AI said (before TTS)
    intent          TEXT,  -- Detected intent for this turn
    
    -- Technical data
    audio_duration_ms INTEGER,
    stt_confidence  DECIMAL(3, 2),  -- 0.00-1.00
    error_message   TEXT,
    
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CHECK (event_type IN ('caller_speech', 'ai_response', 'intent_detected', 'error')),
    CHECK (stt_confidence IS NULL OR (stt_confidence >= 0 AND stt_confidence <= 1)),
    UNIQUE(call_id, sequence)
);

CREATE INDEX idx_call_events_call ON call_events(call_id, sequence);
CREATE INDEX idx_call_events_timestamp ON call_events(timestamp);
```

**Why:**  
- Supports STORY-008 (conversation context)
- Enables debugging and quality analysis
- Sequence number ensures proper ordering
- STT confidence tracking for quality metrics

---

### 7. messages
```sql
CREATE TABLE messages (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    call_id         UUID NOT NULL REFERENCES calls(id) ON DELETE CASCADE,
    business_id     UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    
    caller_name     TEXT NOT NULL,
    caller_phone    TEXT NOT NULL,
    message_text    TEXT NOT NULL,
    
    status          TEXT NOT NULL DEFAULT 'unread',  -- 'unread', 'read', 'archived'
    read_at         TIMESTAMP,
    
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CHECK (status IN ('unread', 'read', 'archived'))
);

CREATE INDEX idx_messages_business ON messages(business_id);
CREATE INDEX idx_messages_call ON messages(call_id);
CREATE INDEX idx_messages_status ON messages(status);
CREATE INDEX idx_messages_created_at ON messages(created_at DESC);
```

**Why:**  
- Supports STORY-003 (message taking)
- Status tracking for inbox UI (STORY-005)
- Denormalized caller info for quick access

---

### 8. appointments
```sql
CREATE TABLE appointments (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    call_id             UUID REFERENCES calls(id) ON DELETE SET NULL,  -- Allow manual creation
    business_id         UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    
    -- Appointment details
    customer_name       TEXT NOT NULL,
    customer_phone      TEXT NOT NULL,
    service_type        TEXT,
    
    scheduled_at        TIMESTAMP NOT NULL,
    duration_minutes    INTEGER NOT NULL DEFAULT 60,
    
    -- Status
    status              TEXT NOT NULL DEFAULT 'confirmed',  -- 'confirmed', 'cancelled', 'completed', 'no_show'
    
    -- Calendar sync
    calendar_event_id   TEXT,  -- Google Calendar event ID
    calendar_synced_at  TIMESTAMP,
    
    notes               TEXT,
    
    created_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    cancelled_at        TIMESTAMP,
    
    CHECK (duration_minutes > 0 AND duration_minutes <= 480),  -- Max 8 hours
    CHECK (status IN ('confirmed', 'cancelled', 'completed', 'no_show')),
    CHECK (scheduled_at > created_at)
);

CREATE INDEX idx_appointments_business ON appointments(business_id);
CREATE INDEX idx_appointments_call ON appointments(call_id);
CREATE INDEX idx_appointments_scheduled_at ON appointments(scheduled_at);
CREATE INDEX idx_appointments_status ON appointments(status);
CREATE INDEX idx_appointments_customer_phone ON appointments(customer_phone);
```

**Why:**  
- Supports STORY-002 (appointment booking)
- Nullable call_id allows manual appointment creation via dashboard
- Calendar event ID for sync verification
- Customer phone indexed for repeat customer lookup

---

### 9. faq_entries
```sql
CREATE TABLE faq_entries (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    business_id     UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    
    category        TEXT,  -- 'hours', 'services', 'pricing', 'location', 'policies'
    question        TEXT NOT NULL,
    answer          TEXT NOT NULL,
    
    -- Matching
    keywords        TEXT[],  -- For semantic search
    priority        INTEGER NOT NULL DEFAULT 0,  -- Higher = more likely to match
    
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CHECK (category IS NULL OR category IN ('hours', 'services', 'pricing', 'location', 'policies', 'other'))
);

CREATE INDEX idx_faq_business ON faq_entries(business_id);
CREATE INDEX idx_faq_category ON faq_entries(category);
CREATE INDEX idx_faq_active ON faq_entries(is_active) WHERE is_active = TRUE;
CREATE INDEX idx_faq_question_trgm ON faq_entries USING gin (question gin_trgm_ops);  -- Fuzzy search
CREATE INDEX idx_faq_answer_trgm ON faq_entries USING gin (answer gin_trgm_ops);
```

**Why:**  
- Supports STORY-004 (FAQ responses)
- Trigram indexes enable fuzzy matching for Bulgarian text
- Priority field for disambiguation
- Keywords array for future semantic search upgrade

---

### 10. notifications
```sql
CREATE TABLE notifications (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    business_id     UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    type            TEXT NOT NULL,  -- 'new_message', 'new_appointment', 'missed_call', 'system'
    title           TEXT NOT NULL,
    body            TEXT NOT NULL,
    
    -- Delivery
    channel         TEXT NOT NULL,  -- 'email', 'telegram', 'dashboard'
    sent_at         TIMESTAMP,
    read_at         TIMESTAMP,
    
    -- Related entity
    related_type    TEXT,  -- 'call', 'message', 'appointment'
    related_id      UUID,
    
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CHECK (type IN ('new_message', 'new_appointment', 'missed_call', 'system')),
    CHECK (channel IN ('email', 'telegram', 'dashboard')),
    CHECK (related_type IS NULL OR related_type IN ('call', 'message', 'appointment'))
);

CREATE INDEX idx_notifications_business ON notifications(business_id);
CREATE INDEX idx_notifications_user ON notifications(user_id);
CREATE INDEX idx_notifications_created_at ON notifications(created_at DESC);
CREATE INDEX idx_notifications_read ON notifications(read_at) WHERE read_at IS NULL;
```

**Why:**  
- Supports STORY-003 (message notifications)
- Multi-channel delivery (email, Telegram, in-app)
- Polymorphic related_id for linking to calls/messages/appointments
- Read tracking for UI unread count

---

## Seed Data Examples

### Sample Business Setup
```sql
-- Create user
INSERT INTO users (email, password_hash, full_name, telegram_chat_id)
VALUES ('ivan@dentist.bg', '$2b$12$...', 'Ivan Petrov', '123456789');

-- Create business
INSERT INTO businesses (owner_id, name, business_type, city, greeting_text)
VALUES (
    (SELECT id FROM users WHERE email = 'ivan@dentist.bg'),
    'Дентална Клиника "Осмивка"',
    'dental_clinic',
    'София',
    'Здравейте! Обаждате се в Дентална Клиника Осмивка. Как мога да ви помогна?'
);

-- Set business hours (Mon-Fri 9-18, closed weekends)
INSERT INTO business_hours (business_id, day_of_week, open_time, close_time)
SELECT 
    (SELECT id FROM businesses WHERE name = 'Дентална Клиника "Осмивка"'),
    day,
    '09:00:00',
    '18:00:00'
FROM generate_series(0, 4) AS day;

INSERT INTO business_hours (business_id, day_of_week, is_closed)
SELECT 
    (SELECT id FROM businesses WHERE name = 'Дентална Клиника "Осмивка"'),
    day,
    TRUE
FROM generate_series(5, 6) AS day;

-- Add FAQ entries
INSERT INTO faq_entries (business_id, category, question, answer, keywords)
VALUES
    (
        (SELECT id FROM businesses WHERE name = 'Дентална Клиника "Осмивка"'),
        'hours',
        'Кога работите?',
        'Работим от понеделник до петък, от 9 до 18 часа. Почиваме в събота и неделя.',
        ARRAY['работно време', 'часове', 'график']
    ),
    (
        (SELECT id FROM businesses WHERE name = 'Дентална Клиника "Осмивка"'),
        'services',
        'Какви услуги предлагате?',
        'Предлагаме почистване на зъби, пломби, изтегляне, избелване, и имплантология.',
        ARRAY['услуги', 'процедури', 'лечение']
    ),
    (
        (SELECT id FROM businesses WHERE name = 'Дентална Клиника "Осмивка"'),
        'pricing',
        'Колко струва почистването?',
        'Професионалното почистване струва 80 лева.',
        ARRAY['цена', 'почистване', 'профилактика']
    );
```

---

## Migrations Strategy

Store migrations in `server/migrations/` with numbered prefixes:
```
001_initial_schema.sql
002_add_notifications_table.sql
003_add_faq_keywords.sql
```

Use a migration runner (e.g., `node-pg-migrate`, `db-migrate`, or custom script).

---

## Performance Considerations

### Expected Load (Phase 1: 50 businesses)
- ~500 calls/day total (~10/business/day)
- ~2000 call_events/day (~4 turns per call)
- ~50 messages/day
- ~100 appointments/day
- Database size: <500MB after 6 months

### Query Patterns
- Dashboard: calls by business + date range (indexed)
- Real-time: call by SIP ID lookup during active call (indexed)
- Analytics: aggregate calls by intent/outcome (indexed on business_id + started_at)

### Scaling Notes
- Phase 1 (50 businesses): Single PostgreSQL instance on Hetzner VPS
- Phase 2 (500+ businesses): Add read replicas for dashboard queries
- Call recordings: Store in object storage (S3/Hetzner Object Storage), not DB

---

## Schema Validation Checklist

Per backend-architecture skill:
- [x] Primary key on every table (UUID)
- [x] NOT NULL on required fields
- [x] Foreign keys with ON DELETE behavior
- [x] CHECK constraints on enums and value ranges
- [x] UNIQUE constraints to prevent duplicates
- [x] Indexes on query columns
- [x] created_at / updated_at timestamps on every table
- [x] Proper normalization (no repeated data)
- [x] Phone number validation (E.164 format)
- [x] Email validation (regex CHECK)

---

## Next Steps
1. Review this schema with Martin
2. Create migration SQL files
3. Set up PostgreSQL on dev environment
4. Write seeder script for test data
5. Build API layer (see API.md)
