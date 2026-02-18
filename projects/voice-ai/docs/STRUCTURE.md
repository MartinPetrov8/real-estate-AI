# VoiceAI — Project Structure

Complete directory layout for Phase 1 implementation.

---

## Repository Root

```
voiceai/
├── README.md
├── LICENSE
├── .gitignore
├── .env.example
├── docker-compose.yml          # Development environment
├── package.json                # Root package.json (monorepo setup)
├── tsconfig.json              # Shared TypeScript config
│
├── docs/                       # ✅ You are here
│   ├── PROBLEM.md
│   ├── USER_STORIES.md
│   ├── SCOPE.md
│   ├── PLAN.md
│   ├── DATA_MODEL.md          # Database schema
│   ├── ARCHITECTURE.md        # System design
│   ├── STRUCTURE.md           # This file
│   ├── API.md                 # REST API spec
│   ├── RESEARCH-TTS-MODELS.md
│   └── ADR/                   # Architecture Decision Records
│       ├── 001-sip-server.md
│       ├── 002-tts-provider.md
│       ├── 003-stt-engine.md
│       ├── 004-llm-choice.md
│       ├── 005-database.md
│       ├── 006-frontend-framework.md
│       └── 007-sip-provider.md
│
├── server/                     # Backend (Node.js + TypeScript)
│   ├── package.json
│   ├── tsconfig.json
│   ├── .env.example
│   │
│   ├── src/
│   │   ├── index.ts           # Main entry point
│   │   │
│   │   ├── orchestrator/      # Call orchestration logic
│   │   │   ├── CallOrchestrator.ts    # Main orchestrator class
│   │   │   ├── CallStateMachine.ts    # Conversation state management
│   │   │   └── types.ts
│   │   │
│   │   ├── services/          # External service integrations
│   │   │   ├── freeswitch.ts  # ESL client for FreeSWITCH
│   │   │   ├── whisper.ts     # Whisper STT API client
│   │   │   ├── llm.ts         # OpenAI/Anthropic client
│   │   │   ├── tts.ts         # ElevenLabs client
│   │   │   ├── calendar.ts    # Google Calendar API
│   │   │   ├── telegram.ts    # Telegram Bot API
│   │   │   └── zadarma.ts     # Zadarma API (number provisioning)
│   │   │
│   │   ├── api/               # REST API (Express.js)
│   │   │   ├── server.ts      # Express app setup
│   │   │   ├── routes/
│   │   │   │   ├── auth.ts    # /api/auth/*
│   │   │   │   ├── businesses.ts  # /api/businesses/*
│   │   │   │   ├── calls.ts   # /api/calls/*
│   │   │   │   ├── messages.ts    # /api/messages/*
│   │   │   │   ├── appointments.ts # /api/appointments/*
│   │   │   │   ├── faqs.ts    # /api/faqs/*
│   │   │   │   └── analytics.ts   # /api/analytics/*
│   │   │   │
│   │   │   ├── middleware/
│   │   │   │   ├── auth.ts    # JWT validation
│   │   │   │   ├── errorHandler.ts
│   │   │   │   └── logger.ts
│   │   │   │
│   │   │   └── validators/    # Request validation (Zod schemas)
│   │   │       ├── business.ts
│   │   │       ├── call.ts
│   │   │       └── faq.ts
│   │   │
│   │   ├── db/                # Database layer
│   │   │   ├── connection.ts  # PostgreSQL connection pool
│   │   │   ├── queries/       # SQL queries (organized by entity)
│   │   │   │   ├── users.ts
│   │   │   │   ├── businesses.ts
│   │   │   │   ├── calls.ts
│   │   │   │   ├── messages.ts
│   │   │   │   ├── appointments.ts
│   │   │   │   └── faqs.ts
│   │   │   │
│   │   │   └── models/        # TypeScript types matching DB schema
│   │   │       ├── User.ts
│   │   │       ├── Business.ts
│   │   │       ├── Call.ts
│   │   │       ├── Message.ts
│   │   │       ├── Appointment.ts
│   │   │       └── FAQ.ts
│   │   │
│   │   ├── utils/             # Shared utilities
│   │   │   ├── logger.ts      # Winston logger
│   │   │   ├── crypto.ts      # Encryption for credentials
│   │   │   ├── validator.ts   # Phone number, email validation
│   │   │   └── audio.ts       # Audio format conversion helpers
│   │   │
│   │   └── config/            # Configuration
│   │       ├── index.ts       # Load and validate env vars
│   │       ├── sip.json       # SIP provider credentials template
│   │       └── voices.json    # ElevenLabs voice IDs
│   │
│   ├── migrations/            # Database migrations
│   │   ├── 001_initial_schema.sql
│   │   ├── 002_add_notifications.sql
│   │   └── migrate.ts         # Migration runner script
│   │
│   ├── scripts/               # Utility scripts
│   │   ├── seed.ts            # Seed test data
│   │   ├── backup-db.sh       # Database backup script
│   │   └── test-call.ts       # Simulate inbound call for testing
│   │
│   └── tests/                 # Unit + integration tests
│       ├── orchestrator/
│       ├── services/
│       └── api/
│
├── ai/                         # AI services (Python)
│   ├── whisper-service/        # Self-hosted Whisper STT
│   │   ├── requirements.txt
│   │   ├── Dockerfile
│   │   ├── main.py            # FastAPI server
│   │   ├── transcribe.py      # Whisper transcription logic
│   │   └── config.py
│   │
│   └── tts-service/           # (Phase 2) Self-hosted TTS
│       └── README.md          # Placeholder for Phase 2
│
├── dashboard/                  # Frontend (Next.js)
│   ├── package.json
│   ├── tsconfig.json
│   ├── next.config.js
│   ├── tailwind.config.js
│   ├── .env.local.example
│   │
│   ├── src/
│   │   ├── app/               # Next.js App Router
│   │   │   ├── layout.tsx     # Root layout
│   │   │   ├── page.tsx       # Landing page
│   │   │   │
│   │   │   ├── login/
│   │   │   │   └── page.tsx
│   │   │   │
│   │   │   ├── dashboard/     # Protected routes
│   │   │   │   ├── layout.tsx # Dashboard layout (sidebar)
│   │   │   │   ├── page.tsx   # Overview
│   │   │   │   │
│   │   │   │   ├── calls/
│   │   │   │   │   ├── page.tsx       # Call log
│   │   │   │   │   └── [id]/page.tsx  # Call details
│   │   │   │   │
│   │   │   │   ├── messages/
│   │   │   │   │   ├── page.tsx       # Message inbox
│   │   │   │   │   └── [id]/page.tsx  # Message detail
│   │   │   │   │
│   │   │   │   ├── appointments/
│   │   │   │   │   ├── page.tsx       # Appointment calendar
│   │   │   │   │   └── [id]/page.tsx  # Appointment detail
│   │   │   │   │
│   │   │   │   ├── settings/
│   │   │   │   │   ├── page.tsx       # Business profile
│   │   │   │   │   ├── faqs/page.tsx  # FAQ editor
│   │   │   │   │   └── voice/page.tsx # Voice selection
│   │   │   │   │
│   │   │   │   └── billing/
│   │   │   │       └── page.tsx
│   │   │   │
│   │   │   └── api/           # (Optional) API routes in Next.js
│   │   │       └── auth/
│   │   │           └── [...nextauth].ts  # NextAuth.js
│   │   │
│   │   ├── components/        # React components
│   │   │   ├── ui/            # Reusable UI components (shadcn/ui)
│   │   │   │   ├── Button.tsx
│   │   │   │   ├── Input.tsx
│   │   │   │   ├── Table.tsx
│   │   │   │   └── ...
│   │   │   │
│   │   │   ├── CallLogTable.tsx
│   │   │   ├── MessageInbox.tsx
│   │   │   ├── AppointmentCalendar.tsx
│   │   │   ├── FAQEditor.tsx
│   │   │   └── Sidebar.tsx
│   │   │
│   │   ├── lib/               # Utilities
│   │   │   ├── api.ts         # API client (fetch wrapper)
│   │   │   ├── auth.ts        # Auth helpers
│   │   │   └── utils.ts       # Misc helpers
│   │   │
│   │   └── types/             # TypeScript types
│   │       ├── api.ts         # API response types
│   │       └── models.ts      # Data models
│   │
│   └── public/                # Static assets
│       ├── logo.svg
│       └── favicon.ico
│
├── freeswitch/                 # FreeSWITCH configuration
│   ├── dialplan/
│   │   └── default.xml        # Inbound call routing
│   │
│   ├── sip_profiles/
│   │   └── external.xml       # SIP provider config (Zadarma)
│   │
│   ├── autoload_configs/
│   │   ├── event_socket.conf.xml  # ESL configuration
│   │   └── modules.conf.xml
│   │
│   └── README.md              # FreeSWITCH setup instructions
│
├── infra/                      # Infrastructure as Code (optional)
│   ├── terraform/             # Hetzner Cloud provisioning
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   └── outputs.tf
│   │
│   └── ansible/               # Server provisioning
│       ├── playbook.yml
│       └── roles/
│           ├── freeswitch/
│           ├── postgresql/
│           └── nginx/
│
└── scripts/                    # Project-wide scripts
    ├── dev.sh                 # Start all services locally
    ├── deploy.sh              # Deploy to production
    ├── backup.sh              # Backup database + recordings
    └── test-e2e.sh            # End-to-end test (simulate call)
```

---

## File Size Estimates

| Directory | Est. Files | Est. Size |
|-----------|-----------|-----------|
| `docs/` | 15 | 500 KB |
| `server/src/` | 50-70 | 2-3 MB |
| `server/migrations/` | 5-10 | 100 KB |
| `server/tests/` | 30-50 | 1-2 MB |
| `ai/whisper-service/` | 5 | 50 KB (code only, model downloaded separately) |
| `dashboard/src/` | 40-60 | 2-3 MB |
| `freeswitch/` | 10 | 50 KB |
| **Total (code only)** | ~200-250 | **8-10 MB** |

---

## Key Files

### `/server/src/orchestrator/CallOrchestrator.ts`
Main orchestration logic. Handles ESL events, coordinates AI services, manages call state.

```typescript
export class CallOrchestrator {
  async handleInboundCall(sipCallId: string, phoneNumber: string): Promise<void>
  async processCallerSpeech(callId: string, audioChunk: Buffer): Promise<void>
  async executeAction(callId: string, action: Action): Promise<void>
  async endCall(callId: string): Promise<void>
}
```

---

### `/server/src/api/routes/calls.ts`
REST API for call log.

```typescript
GET    /api/calls              // List calls (paginated, filterable)
GET    /api/calls/:id          // Get call details
GET    /api/calls/:id/events   // Get conversation transcript
POST   /api/calls/:id/replay   // Replay call audio (for debugging)
```

---

### `/ai/whisper-service/main.py`
FastAPI server for Whisper STT.

```python
@app.post("/transcribe")
async def transcribe(audio: UploadFile, language: str = "bg"):
    # Load audio, run faster-whisper, return transcript
    pass
```

---

### `/dashboard/src/app/dashboard/calls/page.tsx`
Call log UI (Next.js page).

```tsx
export default function CallsPage() {
  const { data: calls } = useSWR('/api/calls', fetcher)
  return <CallLogTable calls={calls} />
}
```

---

### `/freeswitch/dialplan/default.xml`
FreeSWITCH dialplan for inbound calls.

```xml
<extension name="inbound_ai">
  <condition field="destination_number" expression="^(\d+)$">
    <action application="park"/>  <!-- Park call, orchestrator takes over via ESL -->
  </condition>
</extension>
```

---

## Development Workflow

### 1. Start local environment
```bash
# Terminal 1: PostgreSQL + FreeSWITCH via Docker
docker-compose up

# Terminal 2: Whisper STT service
cd ai/whisper-service
python main.py

# Terminal 3: Backend server
cd server
npm run dev

# Terminal 4: Dashboard
cd dashboard
npm run dev
```

---

### 2. Test end-to-end
```bash
# Simulate inbound call
npm run test:call -- --phone=+359881234567 --business=dentist-sofia
```

---

### 3. Run migrations
```bash
cd server
npm run migrate
```

---

### 4. Seed test data
```bash
cd server
npm run seed
```

---

## Deployment Structure (Production)

```
/opt/voiceai/
├── server/                    # Node.js app
│   ├── dist/                  # Compiled TypeScript
│   └── .env                   # Production env vars
│
├── ai/
│   └── whisper-service/
│
├── dashboard/
│   └── .next/                 # Next.js build output
│
└── logs/
    ├── server.log
    ├── freeswitch.log
    └── whisper.log
```

---

## Git Ignore

Key items for `.gitignore`:

```gitignore
# Environment
.env
.env.local
.env.production

# Dependencies
node_modules/
__pycache__/
*.pyc

# Build outputs
dist/
.next/
build/

# Database
*.db
*.db-journal

# Logs
*.log
logs/

# Secrets
server/config/sip.json         # SIP credentials (use .example template)
*.pem
*.key

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db
```

---

## Configuration Files

### `docker-compose.yml` (Development)

```yaml
version: '3.8'
services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: voiceai_dev
      POSTGRES_USER: voiceai
      POSTGRES_PASSWORD: dev123
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  freeswitch:
    image: drachtio/freeswitch:latest
    ports:
      - "5060:5060/udp"        # SIP
      - "16384-32768:16384-32768/udp"  # RTP
      - "8021:8021"            # ESL
    volumes:
      - ./freeswitch:/etc/freeswitch

volumes:
  postgres_data:
```

---

### `server/.env.example`

```env
# Server
NODE_ENV=development
PORT=3000

# Database
DATABASE_URL=postgresql://voiceai:dev123@localhost:5432/voiceai_dev

# FreeSWITCH
FREESWITCH_HOST=localhost
FREESWITCH_PORT=8021
FREESWITCH_PASSWORD=ClueCon

# AI Services
WHISPER_API_URL=http://localhost:8001
OPENAI_API_KEY=sk-...
ELEVENLABS_API_KEY=...

# Google Calendar
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...

# Telegram
TELEGRAM_BOT_TOKEN=...

# JWT
JWT_SECRET=your-secret-key-here
```

---

### `dashboard/.env.local.example`

```env
NEXT_PUBLIC_API_URL=http://localhost:3000/api
NEXTAUTH_SECRET=your-nextauth-secret
NEXTAUTH_URL=http://localhost:3001
```

---

## Package Dependencies

### `server/package.json` (key dependencies)

```json
{
  "dependencies": {
    "express": "^4.18.2",
    "pg": "^8.11.0",
    "esl": "^0.3.2",
    "openai": "^4.28.0",
    "axios": "^1.6.7",
    "bcrypt": "^5.1.1",
    "jsonwebtoken": "^9.0.2",
    "winston": "^3.11.0",
    "zod": "^3.22.4"
  },
  "devDependencies": {
    "typescript": "^5.3.3",
    "@types/node": "^20.11.16",
    "@types/express": "^4.17.21",
    "ts-node": "^10.9.2",
    "nodemon": "^3.0.3"
  }
}
```

---

### `dashboard/package.json` (key dependencies)

```json
{
  "dependencies": {
    "next": "^14.1.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "swr": "^2.2.5",
    "tailwindcss": "^3.4.1",
    "@radix-ui/react-dialog": "^1.0.5",
    "date-fns": "^3.3.1"
  },
  "devDependencies": {
    "typescript": "^5.3.3",
    "@types/react": "^18.2.55"
  }
}
```

---

### `ai/whisper-service/requirements.txt`

```txt
fastapi==0.109.2
uvicorn==0.27.1
faster-whisper==1.0.0
python-multipart==0.0.9
```

---

## Summary

This structure supports:
- **Monorepo organization** — Server, dashboard, AI services in one repo
- **Clear separation** — Orchestrator, API, AI services are decoupled
- **Scalability** — Easy to split services later if needed
- **Developer experience** — Simple to run locally with docker-compose
- **Production-ready** — Migration scripts, logging, config management
