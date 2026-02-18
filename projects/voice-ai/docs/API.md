# VoiceAI — REST API Specification (Phase 1)

**Base URL:** `https://api.voiceai.bg` (production) or `http://localhost:3000/api` (development)  
**Authentication:** JWT tokens (httpOnly cookies)  
**Response Format:** JSON

---

## API Conventions

### Response Envelope
```json
{
  "data": [...],           // The actual response data
  "meta": {                // Metadata (pagination, totals)
    "total": 150,
    "page": 1,
    "per_page": 50,
    "pages": 3
  },
  "errors": null           // Array of error objects (null if success)
}
```

### Error Response
```json
{
  "data": null,
  "errors": [
    {
      "code": "VALIDATION_ERROR",
      "message": "Invalid email format",
      "field": "email"
    }
  ]
}
```

### HTTP Status Codes
| Code | Meaning |
|------|---------|
| 200 | Success (GET, PUT, DELETE) |
| 201 | Created (POST) |
| 400 | Bad Request (validation error) |
| 401 | Unauthorized (missing/invalid JWT) |
| 403 | Forbidden (authenticated but not allowed) |
| 404 | Not Found |
| 409 | Conflict (duplicate resource) |
| 422 | Unprocessable Entity (business logic error) |
| 500 | Internal Server Error |

### Pagination
All list endpoints support pagination:
- Query params: `?page=1&per_page=50`
- Default: `page=1`, `per_page=50`
- Max: `per_page=200`

### Filtering & Sorting
- Filtering: `?status=active&created_after=2026-02-01`
- Sorting: `?sort=created_at&order=desc`

---

## Authentication Endpoints

### POST /api/auth/register
Register a new user account.

**Request:**
```json
{
  "email": "ivan@dentist.bg",
  "password": "SecurePass123!",
  "full_name": "Ivan Petrov",
  "phone": "+359881234567"
}
```

**Response (201 Created):**
```json
{
  "data": {
    "user": {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "email": "ivan@dentist.bg",
      "full_name": "Ivan Petrov",
      "created_at": "2026-02-18T10:30:00Z"
    },
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  },
  "meta": null,
  "errors": null
}
```

**Errors:**
- `409 CONFLICT` — Email already registered
- `400 VALIDATION_ERROR` — Invalid email or weak password

---

### POST /api/auth/login
Authenticate and receive JWT token.

**Request:**
```json
{
  "email": "ivan@dentist.bg",
  "password": "SecurePass123!"
}
```

**Response (200 OK):**
```json
{
  "data": {
    "user": {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "email": "ivan@dentist.bg",
      "full_name": "Ivan Petrov"
    },
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  },
  "meta": null,
  "errors": null
}
```

**Errors:**
- `401 UNAUTHORIZED` — Invalid credentials

**Notes:**
- Token is also set as httpOnly cookie for web dashboard
- Token expires in 7 days (refresh via `/auth/refresh`)

---

### POST /api/auth/logout
Invalidate JWT token.

**Request:** (No body, token in cookie)

**Response (200 OK):**
```json
{
  "data": {"message": "Logged out successfully"},
  "meta": null,
  "errors": null
}
```

---

### POST /api/auth/refresh
Refresh JWT token before expiry.

**Request:** (No body, token in cookie)

**Response (200 OK):**
```json
{
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  },
  "meta": null,
  "errors": null
}
```

---

## Business Endpoints

### POST /api/businesses
Create a new business profile.

**Request:**
```json
{
  "name": "Дентална Клиника Осмивка",
  "business_type": "dental_clinic",
  "city": "София",
  "address": "ул. Витоша 15",
  "greeting_text": "Здравейте! Обаждате се в Дентална Клиника Осмивка.",
  "language": "bg"
}
```

**Response (201 Created):**
```json
{
  "data": {
    "id": "b1234567-e29b-41d4-a716-446655440000",
    "owner_id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Дентална Клиника Осмивка",
    "business_type": "dental_clinic",
    "city": "София",
    "status": "trial",
    "trial_ends_at": "2026-03-18T10:30:00Z",
    "created_at": "2026-02-18T10:30:00Z"
  },
  "meta": null,
  "errors": null
}
```

**Errors:**
- `400 VALIDATION_ERROR` — Missing required fields
- `422 BUSINESS_LIMIT_REACHED` — User has max businesses (limit: 1 in trial)

---

### GET /api/businesses
List all businesses owned by authenticated user.

**Response (200 OK):**
```json
{
  "data": [
    {
      "id": "b1234567-e29b-41d4-a716-446655440000",
      "name": "Дентална Клиника Осмивка",
      "business_type": "dental_clinic",
      "city": "София",
      "status": "active",
      "phone_numbers": [
        {
          "id": "p1234567-e29b-41d4-a716-446655440000",
          "phone_number": "+359 2 123 4567",
          "status": "active"
        }
      ],
      "created_at": "2026-02-18T10:30:00Z"
    }
  ],
  "meta": {
    "total": 1,
    "page": 1,
    "per_page": 50
  },
  "errors": null
}
```

---

### GET /api/businesses/:id
Get business details.

**Response (200 OK):**
```json
{
  "data": {
    "id": "b1234567-e29b-41d4-a716-446655440000",
    "name": "Дентална Клиника Осмивка",
    "business_type": "dental_clinic",
    "city": "София",
    "address": "ул. Витоша 15",
    "website": "https://osmivka.bg",
    "greeting_text": "Здравейте! Обаждате се в Дентална Клиnika Осмивка.",
    "language": "bg",
    "status": "active",
    "subscription_tier": "starter",
    "business_hours": [
      {
        "day_of_week": 0,
        "open_time": "09:00:00",
        "close_time": "18:00:00",
        "is_closed": false
      }
    ],
    "created_at": "2026-02-18T10:30:00Z"
  },
  "meta": null,
  "errors": null
}
```

**Errors:**
- `404 NOT_FOUND` — Business doesn't exist
- `403 FORBIDDEN` — Business belongs to another user

---

### PUT /api/businesses/:id
Update business profile.

**Request:**
```json
{
  "name": "Дентална Клиника Осмивка 2",
  "greeting_text": "Здравейте! Тук е Осмивка 2.",
  "website": "https://osmivka2.bg"
}
```

**Response (200 OK):**
```json
{
  "data": {
    "id": "b1234567-e29b-41d4-a716-446655440000",
    "name": "Дентална Клиника Осмивка 2",
    "greeting_text": "Здравейте! Тук е Осмивка 2.",
    "updated_at": "2026-02-18T11:00:00Z"
  },
  "meta": null,
  "errors": null
}
```

---

### DELETE /api/businesses/:id
Delete business (soft delete, 30-day grace period).

**Response (200 OK):**
```json
{
  "data": {
    "message": "Business marked for deletion. Will be permanently deleted on 2026-03-20.",
    "deleted_at": "2026-02-18T11:00:00Z"
  },
  "meta": null,
  "errors": null
}
```

---

## Call Endpoints

### GET /api/calls
List calls for a business.

**Query params:**
- `business_id` (required)
- `page`, `per_page` (pagination)
- `status` (filter: `in_progress`, `completed`, `failed`)
- `intent` (filter: `appointment`, `faq`, `message`)
- `date_from`, `date_to` (ISO 8601 dates)
- `sort` (default: `started_at`)
- `order` (`asc` or `desc`, default: `desc`)

**Example:** `GET /api/calls?business_id=b1234567&date_from=2026-02-01&status=completed`

**Response (200 OK):**
```json
{
  "data": [
    {
      "id": "c1234567-e29b-41d4-a716-446655440000",
      "business_id": "b1234567-e29b-41d4-a716-446655440000",
      "caller_number": "+359881234567",
      "caller_name": "Ivan Petrov",
      "started_at": "2026-02-18T10:00:00Z",
      "ended_at": "2026-02-18T10:03:45Z",
      "duration_seconds": 225,
      "intent": "appointment",
      "outcome": "completed",
      "recording_url": "https://recordings.voiceai.bg/c1234567.mp3",
      "total_cost_eur": 0.0123
    }
  ],
  "meta": {
    "total": 150,
    "page": 1,
    "per_page": 50,
    "pages": 3
  },
  "errors": null
}
```

---

### GET /api/calls/:id
Get call details with full conversation transcript.

**Response (200 OK):**
```json
{
  "data": {
    "id": "c1234567-e29b-41d4-a716-446655440000",
    "business_id": "b1234567-e29b-41d4-a716-446655440000",
    "caller_number": "+359881234567",
    "caller_name": "Ivan Petrov",
    "started_at": "2026-02-18T10:00:00Z",
    "ended_at": "2026-02-18T10:03:45Z",
    "duration_seconds": 225,
    "intent": "appointment",
    "outcome": "completed",
    "recording_url": "https://recordings.voiceai.bg/c1234567.mp3",
    "conversation": [
      {
        "id": "e1234567-0001",
        "event_type": "ai_response",
        "timestamp": "2026-02-18T10:00:05Z",
        "response_text": "Здравейте! Обаждате се в Дентална Клиника Осмивка. Как мога да ви помогна?",
        "sequence": 1
      },
      {
        "id": "e1234567-0002",
        "event_type": "caller_speech",
        "timestamp": "2026-02-18T10:00:12Z",
        "transcript": "Искам да запиша час за почистване.",
        "stt_confidence": 0.94,
        "sequence": 2
      },
      {
        "id": "e1234567-0003",
        "event_type": "ai_response",
        "timestamp": "2026-02-18T10:00:15Z",
        "response_text": "Разбирам. Имаме свободни часове утре в 10 и 14 часа. Кой ви устройва?",
        "intent": "appointment",
        "sequence": 3
      }
    ],
    "total_cost_eur": 0.0123,
    "stt_latency_ms": 650,
    "llm_latency_ms": 920,
    "tts_latency_ms": 580
  },
  "meta": null,
  "errors": null
}
```

---

## Message Endpoints

### GET /api/messages
List messages for a business.

**Query params:**
- `business_id` (required)
- `status` (filter: `unread`, `read`, `archived`)
- `page`, `per_page`

**Example:** `GET /api/messages?business_id=b1234567&status=unread`

**Response (200 OK):**
```json
{
  "data": [
    {
      "id": "m1234567-e29b-41d4-a716-446655440000",
      "business_id": "b1234567-e29b-41d4-a716-446655440000",
      "call_id": "c1234567-e29b-41d4-a716-446655440000",
      "caller_name": "Maria Ivanova",
      "caller_phone": "+359881234568",
      "message_text": "Моля обадете ми се за промяна на час.",
      "status": "unread",
      "created_at": "2026-02-18T11:00:00Z"
    }
  ],
  "meta": {
    "total": 12,
    "unread_count": 5,
    "page": 1,
    "per_page": 50
  },
  "errors": null
}
```

---

### GET /api/messages/:id
Get message details.

**Response (200 OK):**
```json
{
  "data": {
    "id": "m1234567-e29b-41d4-a716-446655440000",
    "business_id": "b1234567-e29b-41d4-a716-446655440000",
    "call_id": "c1234567-e29b-41d4-a716-446655440000",
    "caller_name": "Maria Ivanova",
    "caller_phone": "+359881234568",
    "message_text": "Моля обадете ми се за промяна на час. Имам ангажимент в сряда.",
    "status": "unread",
    "created_at": "2026-02-18T11:00:00Z",
    "read_at": null
  },
  "meta": null,
  "errors": null
}
```

---

### PUT /api/messages/:id
Mark message as read/archived.

**Request:**
```json
{
  "status": "read"
}
```

**Response (200 OK):**
```json
{
  "data": {
    "id": "m1234567-e29b-41d4-a716-446655440000",
    "status": "read",
    "read_at": "2026-02-18T12:00:00Z"
  },
  "meta": null,
  "errors": null
}
```

---

### DELETE /api/messages/:id
Delete message.

**Response (200 OK):**
```json
{
  "data": {"message": "Message deleted"},
  "meta": null,
  "errors": null
}
```

---

## Appointment Endpoints

### GET /api/appointments
List appointments for a business.

**Query params:**
- `business_id` (required)
- `status` (filter: `confirmed`, `cancelled`, `completed`)
- `date_from`, `date_to`
- `sort` (default: `scheduled_at`)

**Example:** `GET /api/appointments?business_id=b1234567&date_from=2026-02-18&status=confirmed`

**Response (200 OK):**
```json
{
  "data": [
    {
      "id": "a1234567-e29b-41d4-a716-446655440000",
      "business_id": "b1234567-e29b-41d4-a716-446655440000",
      "call_id": "c1234567-e29b-41d4-a716-446655440000",
      "customer_name": "Ivan Petrov",
      "customer_phone": "+359881234567",
      "service_type": "cleaning",
      "scheduled_at": "2026-02-19T10:00:00Z",
      "duration_minutes": 60,
      "status": "confirmed",
      "calendar_event_id": "google_cal_event_123",
      "created_at": "2026-02-18T10:03:00Z"
    }
  ],
  "meta": {
    "total": 25,
    "page": 1,
    "per_page": 50
  },
  "errors": null
}
```

---

### GET /api/appointments/:id
Get appointment details.

**Response (200 OK):**
```json
{
  "data": {
    "id": "a1234567-e29b-41d4-a716-446655440000",
    "business_id": "b1234567-e29b-41d4-a716-446655440000",
    "call_id": "c1234567-e29b-41d4-a716-446655440000",
    "customer_name": "Ivan Petrov",
    "customer_phone": "+359881234567",
    "service_type": "cleaning",
    "scheduled_at": "2026-02-19T10:00:00Z",
    "duration_minutes": 60,
    "status": "confirmed",
    "notes": "Пациентът иска да промени часа ако е възможно.",
    "calendar_event_id": "google_cal_event_123",
    "calendar_synced_at": "2026-02-18T10:03:05Z",
    "created_at": "2026-02-18T10:03:00Z"
  },
  "meta": null,
  "errors": null
}
```

---

### POST /api/appointments
Manually create appointment (not via call).

**Request:**
```json
{
  "business_id": "b1234567-e29b-41d4-a716-446655440000",
  "customer_name": "Elena Todorova",
  "customer_phone": "+359881234569",
  "service_type": "whitening",
  "scheduled_at": "2026-02-20T14:00:00Z",
  "duration_minutes": 90,
  "notes": "Първо посещение"
}
```

**Response (201 Created):**
```json
{
  "data": {
    "id": "a2345678-e29b-41d4-a716-446655440000",
    "status": "confirmed",
    "calendar_event_id": "google_cal_event_124",
    "created_at": "2026-02-18T13:00:00Z"
  },
  "meta": null,
  "errors": null
}
```

**Errors:**
- `409 CONFLICT` — Time slot already booked
- `422 INVALID_TIME` — Scheduled time is in the past

---

### PUT /api/appointments/:id
Update appointment (reschedule or change status).

**Request:**
```json
{
  "scheduled_at": "2026-02-20T11:00:00Z",
  "notes": "Пациентът поиска по-ранен час."
}
```

**Response (200 OK):**
```json
{
  "data": {
    "id": "a1234567-e29b-41d4-a716-446655440000",
    "scheduled_at": "2026-02-20T11:00:00Z",
    "calendar_event_id": "google_cal_event_123",
    "calendar_synced_at": "2026-02-18T13:05:00Z",
    "updated_at": "2026-02-18T13:05:00Z"
  },
  "meta": null,
  "errors": null
}
```

---

### DELETE /api/appointments/:id
Cancel appointment.

**Response (200 OK):**
```json
{
  "data": {
    "id": "a1234567-e29b-41d4-a716-446655440000",
    "status": "cancelled",
    "cancelled_at": "2026-02-18T13:10:00Z"
  },
  "meta": null,
  "errors": null
}
```

**Note:** Also deletes Google Calendar event if synced.

---

## FAQ Endpoints

### GET /api/faqs
List FAQ entries for a business.

**Query params:**
- `business_id` (required)
- `category` (filter)
- `is_active` (filter: `true` or `false`)

**Response (200 OK):**
```json
{
  "data": [
    {
      "id": "f1234567-e29b-41d4-a716-446655440000",
      "business_id": "b1234567-e29b-41d4-a716-446655440000",
      "category": "hours",
      "question": "Кога работите?",
      "answer": "Работим от понеделник до петък, от 9 до 18 часа.",
      "keywords": ["работно време", "часове", "график"],
      "priority": 10,
      "is_active": true,
      "created_at": "2026-02-18T10:30:00Z"
    }
  ],
  "meta": {
    "total": 15,
    "page": 1,
    "per_page": 50
  },
  "errors": null
}
```

---

### POST /api/faqs
Create new FAQ entry.

**Request:**
```json
{
  "business_id": "b1234567-e29b-41d4-a716-446655440000",
  "category": "pricing",
  "question": "Колко струва почистването?",
  "answer": "Професионалното почистване струва 80 лева.",
  "keywords": ["цена", "почистване", "профилактика"],
  "priority": 5
}
```

**Response (201 Created):**
```json
{
  "data": {
    "id": "f2345678-e29b-41d4-a716-446655440000",
    "category": "pricing",
    "question": "Колко струва почистването?",
    "answer": "Професионалното почистване струва 80 лева.",
    "is_active": true,
    "created_at": "2026-02-18T14:00:00Z"
  },
  "meta": null,
  "errors": null
}
```

---

### PUT /api/faqs/:id
Update FAQ entry.

**Request:**
```json
{
  "answer": "Професионалното почистване струва 90 лева (нова цена от март 2026).",
  "priority": 10
}
```

**Response (200 OK):**
```json
{
  "data": {
    "id": "f1234567-e29b-41d4-a716-446655440000",
    "answer": "Професионалното почистване струва 90 лева (нова цена от март 2026).",
    "priority": 10,
    "updated_at": "2026-02-18T14:05:00Z"
  },
  "meta": null,
  "errors": null
}
```

---

### DELETE /api/faqs/:id
Delete FAQ entry.

**Response (200 OK):**
```json
{
  "data": {"message": "FAQ deleted"},
  "meta": null,
  "errors": null
}
```

---

## Analytics Endpoints

### GET /api/analytics/calls
Get call statistics for a business.

**Query params:**
- `business_id` (required)
- `date_from`, `date_to` (ISO 8601 dates)
- `group_by` (`day`, `week`, `month`, default: `day`)

**Example:** `GET /api/analytics/calls?business_id=b1234567&date_from=2026-02-01&date_to=2026-02-28&group_by=day`

**Response (200 OK):**
```json
{
  "data": {
    "total_calls": 150,
    "total_duration_minutes": 450,
    "avg_duration_seconds": 180,
    "by_intent": {
      "appointment": 60,
      "faq": 70,
      "message": 15,
      "unknown": 5
    },
    "by_outcome": {
      "completed": 140,
      "failed": 5,
      "caller_hangup": 5
    },
    "by_day": [
      {
        "date": "2026-02-01",
        "calls": 5,
        "duration_minutes": 15
      },
      {
        "date": "2026-02-02",
        "calls": 8,
        "duration_minutes": 24
      }
    ],
    "total_cost_eur": 1.85
  },
  "meta": null,
  "errors": null
}
```

---

### GET /api/analytics/costs
Get cost breakdown for a business.

**Query params:**
- `business_id` (required)
- `date_from`, `date_to`

**Response (200 OK):**
```json
{
  "data": {
    "total_cost_eur": 15.75,
    "breakdown": {
      "sip_provider": 10.00,
      "llm": 1.85,
      "tts": 3.50,
      "stt": 0.15,
      "other": 0.25
    },
    "calls": 150,
    "cost_per_call": 0.105
  },
  "meta": null,
  "errors": null
}
```

---

## Settings Endpoints

### POST /api/settings/calendar/connect
Connect Google Calendar (OAuth flow).

**Request:**
```json
{
  "business_id": "b1234567-e29b-41d4-a716-446655440000",
  "auth_code": "4/0Adeu5BW..."  // OAuth authorization code from Google
}
```

**Response (200 OK):**
```json
{
  "data": {
    "calendar_provider": "google",
    "calendar_connected": true,
    "calendar_email": "ivan@dentist.bg"
  },
  "meta": null,
  "errors": null
}
```

---

### POST /api/settings/telegram/link
Link Telegram account for notifications.

**Request:**
```json
{
  "telegram_code": "ABC123"  // One-time code from Telegram bot
}
```

**Response (200 OK):**
```json
{
  "data": {
    "telegram_linked": true,
    "telegram_username": "@ivan_dentist"
  },
  "meta": null,
  "errors": null
}
```

---

## Webhooks (Future)

### POST /api/webhooks/telegram
Receive Telegram bot updates (configured in Telegram Bot API).

### POST /api/webhooks/freeswitch
Receive FreeSWITCH events (alternative to ESL).

---

## Rate Limiting

### Limits (per IP, per hour):
- Auth endpoints: 10 requests/hour
- GET endpoints: 1000 requests/hour
- POST/PUT/DELETE: 100 requests/hour

### Response when rate-limited (429):
```json
{
  "data": null,
  "errors": [
    {
      "code": "RATE_LIMIT_EXCEEDED",
      "message": "Too many requests. Try again in 30 minutes.",
      "retry_after": 1800
    }
  ]
}
```

---

## API Versioning

### Current: v1 (implicit)
- Base URL: `/api/...` (v1 is default)

### Future versions:
- `/api/v2/...` (when breaking changes needed)
- Old versions supported for 12 months after deprecation notice

---

## Changelog

### 2026-02-18 — v1.0 (Phase 1)
- Initial API release
- Auth, businesses, calls, messages, appointments, FAQs, analytics

### Future (Phase 2+):
- Outbound call API
- SMS/WhatsApp integration
- Voice customization endpoints
- Advanced analytics (sentiment, transcription search)

---

## SDK / Client Libraries (Future)

Planned:
- JavaScript/TypeScript client (for dashboard)
- Python client (for integrations)
- PHP client (for WordPress plugin)

---

## OpenAPI Specification

Full OpenAPI 3.0 spec available at: `/api/openapi.json` (to be generated from this doc).

---

## Summary

This API follows REST conventions, uses JWT auth, and returns consistent JSON envelopes. All list endpoints are paginated, filterable, and sortable. Error responses include actionable codes and messages.

The API is designed for the Next.js dashboard (Phase 1) but can support future integrations (Zapier, Make, custom apps).
