# ADR-005: Database Choice

**Date:** 2026-02-18  
**Status:** Accepted

---

## DECISION
Use **PostgreSQL 15+** as the primary database.

---

## CONTEXT
We need a database to store:
- Business configuration (profiles, FAQs, hours, phone numbers)
- Call logs and transcripts (calls, call_events)
- Side effects (messages, appointments)
- User accounts and authentication

Requirements:
- **ACID compliance:** Appointments and messages must never be lost
- **Relational integrity:** Foreign keys, constraints to prevent data corruption
- **Complex queries:** Dashboard needs analytics (calls by date, intent breakdown, cost tracking)
- **JSON support:** Store calendar credentials, LLM conversation context
- **Scalability:** Handle 50 businesses (Phase 1) → 500+ (Phase 2)
- **Cost:** Affordable on a single VPS

---

## OPTIONS

### Option 1: PostgreSQL 15+ — **CHOSEN**
**Type:** Relational database (ACID, SQL)

**Pros:**
- **ACID compliance:** Transactions ensure data integrity (critical for bookings)
- **Foreign keys + constraints:** Prevent orphaned records, enforce business rules
- **JSONB support:** Flexible storage for calendar credentials, conversation context
- **Full-text search:** For FAQ matching (pg_trgm extension)
- **Excellent performance:** Handles 10K+ queries/sec on modest hardware
- **Battle-tested:** Used by millions of production apps
- **Open source:** No vendor lock-in, no licensing fees
- **Great Node.js support:** `pg` library is mature and well-documented

**Cons:**
- Requires more setup than SQLite (but still straightforward)
- Vertical scaling limits (but we won't hit them until 10K+ businesses)

**Resource usage:**
- RAM: ~200-500MB (Phase 1)
- Disk: ~10GB (1 year of call data for 50 businesses)
- CPU: Negligible for our query volume

**Verdict:** Industry-standard choice for B2B SaaS.

---

### Option 2: MySQL 8.0
**Type:** Relational database (ACID, SQL)

**Pros:**
- Similar to PostgreSQL (ACID, foreign keys)
- Slightly faster for simple queries (but negligible difference)

**Cons:**
- **Weaker JSON support** than PostgreSQL (JSONB in Postgres is superior)
- **Less powerful full-text search** (relevant for FAQ matching)
- PostgreSQL has better adherence to SQL standards
- MariaDB fork confusion (ecosystem fragmentation)

**Verdict:** No compelling reason to choose over PostgreSQL.

---

### Option 3: SQLite
**Type:** Embedded database (file-based)

**Pros:**
- **Zero setup:** Just a file, no server process
- **Lightweight:** <1MB RAM
- **Perfect for development**

**Cons:**
- **No concurrent writes:** Only one writer at a time (dealbreaker for multi-user dashboard)
- **No network access:** Can't separate DB and app server
- **Limited scalability:** Not designed for web apps with multiple connections
- **Foreign keys OFF by default** (common source of bugs)

**Verdict:** Great for dev/testing, but NOT for production SaaS.

---

### Option 4: MongoDB
**Type:** NoSQL document database

**Pros:**
- Flexible schema (but we DON'T need flexibility — our schema is well-defined)
- Good for unstructured data

**Cons:**
- **No foreign keys** (must enforce relationships in application code — risky)
- **No transactions** (historically — newer versions have them but more complex)
- **Overkill for structured data** (businesses, calls, appointments are perfectly relational)
- **Harder to query** (aggregation pipelines vs SQL joins)
- Larger memory footprint

**Verdict:** Wrong tool for the job. Use relational data → relational database.

---

### Option 5: Supabase (PostgreSQL as a Service)
**Type:** Managed PostgreSQL with extras (auth, realtime, storage)

**Pros:**
- Zero database management
- Built-in auth (could replace our JWT logic)
- Real-time subscriptions (useful for live dashboard updates)
- Free tier: 500MB database, 1GB file storage

**Cons:**
- **Vendor lock-in** (harder to migrate than self-hosted Postgres)
- **Cost at scale:** $25/mo for 8GB database (we'll hit this at ~200 businesses)
- **Latency:** Extra network hop vs localhost Postgres
- Not needed for MVP (we can manage Postgres ourselves)

**Verdict:** Interesting for rapid prototyping, but we'll outgrow free tier quickly. Self-hosted is better long-term.

---

### Option 6: PlanetScale (MySQL as a Service)
**Type:** Managed MySQL with branching

**Pros:**
- Cool branching workflow (like Git for schemas)

**Cons:**
- Same vendor lock-in issues as Supabase
- MySQL (weaker than Postgres for our use case)
- Pricing: $29/mo for production (vs €0 for self-hosted)

**Verdict:** Not worth the cost or lock-in.

---

## CHOSEN
**PostgreSQL 15+ (self-hosted on Hetzner VPS)**

### Why PostgreSQL wins:
1. **ACID + Foreign Keys:** Data integrity is critical (can't lose appointments)
2. **JSONB:** Perfect for flexible fields (calendar credentials, LLM context)
3. **pg_trgm:** Fuzzy text matching for Bulgarian FAQ search
4. **Mature ecosystem:** `pg` library for Node.js, `pg_dump` for backups
5. **Cost:** Free (open source), runs on same VPS as app
6. **Scalability:** Handles 500+ businesses easily with read replicas if needed

### Why self-hosted (vs managed):
- **Cost:** €0/month vs €25-50/month for Supabase/PlanetScale
- **Control:** Full access to optimize queries, indexes, extensions
- **Latency:** Localhost connection (~1ms) vs network (~20-50ms)
- **Privacy:** Data never leaves our VPS (GDPR compliance simpler)

---

## CONSEQUENCES

### Positive:
- Rock-solid data integrity (foreign keys, constraints, transactions)
- Fast complex queries (joins, aggregations for analytics)
- JSON flexibility where needed (credentials, metadata)
- No vendor lock-in

### Negative:
- Must manage backups ourselves (but `pg_dump` is simple)
- Must monitor disk space (but call data grows slowly)
- Vertical scaling limit (~10K businesses on single instance)

### Mitigation:
- **Backups:** Daily `pg_dump` to S3-compatible storage (Hetzner Object Storage)
- **Monitoring:** Disk space alerts via Telegram bot
- **Scaling:** Add read replicas if dashboard queries slow down (Phase 3+)

---

## IMPLEMENTATION NOTES

### Installation (Hetzner VPS, Ubuntu 22.04)
```bash
# Install PostgreSQL 15
sudo apt update
sudo apt install postgresql-15 postgresql-contrib-15

# Enable extensions
sudo -u postgres psql -c "CREATE EXTENSION IF NOT EXISTS pg_trgm;"
sudo -u postgres psql -c "CREATE EXTENSION IF NOT EXISTS uuid-ossp;"
```

### Connection from Node.js
```typescript
// server/src/db/connection.ts
import { Pool } from 'pg';

export const pool = new Pool({
  host: process.env.DATABASE_HOST || 'localhost',
  port: parseInt(process.env.DATABASE_PORT || '5432'),
  database: process.env.DATABASE_NAME || 'voiceai',
  user: process.env.DATABASE_USER || 'voiceai',
  password: process.env.DATABASE_PASSWORD,
  max: 20,  // Connection pool size
  idleTimeoutMillis: 30000,
  connectionTimeoutMillis: 2000
});

// Test connection
pool.query('SELECT NOW()', (err, res) => {
  if (err) {
    console.error('Database connection failed:', err);
    process.exit(1);
  }
  console.log('Database connected:', res.rows[0].now);
});
```

### Migration Strategy
Use numbered SQL files + custom runner:

```bash
# server/migrations/
001_initial_schema.sql
002_add_notifications.sql
003_add_faq_keywords.sql
```

```typescript
// server/migrations/migrate.ts
import { pool } from '../src/db/connection';
import fs from 'fs';
import path from 'path';

async function runMigrations() {
  const files = fs.readdirSync(__dirname)
    .filter(f => f.endsWith('.sql'))
    .sort();
  
  for (const file of files) {
    const sql = fs.readFileSync(path.join(__dirname, file), 'utf8');
    console.log(`Running migration: ${file}`);
    await pool.query(sql);
  }
  
  console.log('All migrations completed');
}
```

### Backup Script
```bash
#!/bin/bash
# server/scripts/backup-db.sh

BACKUP_DIR="/opt/backups/postgres"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
FILENAME="voiceai_${TIMESTAMP}.sql"

mkdir -p $BACKUP_DIR

# Dump database
pg_dump -U voiceai voiceai > "${BACKUP_DIR}/${FILENAME}"

# Compress
gzip "${BACKUP_DIR}/${FILENAME}"

# Upload to S3 (Hetzner Object Storage)
s3cmd put "${BACKUP_DIR}/${FILENAME}.gz" s3://voiceai-backups/

# Keep only last 7 days locally
find $BACKUP_DIR -name "*.gz" -mtime +7 -delete

echo "Backup completed: ${FILENAME}.gz"
```

---

## SCHEMA VALIDATION (Backend Architecture Compliance)

Following `/home/node/.openclaw/workspace/skills/backend-architecture/SKILL.md`:

✅ **Every table has:**
- Primary key (UUID)
- NOT NULL on required fields
- Foreign keys with ON DELETE behavior
- CHECK constraints on enums
- UNIQUE constraints to prevent duplicates
- Indexes on query columns
- created_at / updated_at timestamps

✅ **Normalized:**
- No duplicate data
- Foreign keys enforce relationships
- Separate tables for separate entities

✅ **Idempotent operations:**
- Use UPSERT for call events (ON CONFLICT)

---

## PERFORMANCE OPTIMIZATION

### Key Indexes (already in schema):
```sql
-- Most common queries
CREATE INDEX idx_calls_business ON calls(business_id);
CREATE INDEX idx_calls_started_at ON calls(started_at DESC);

-- Dashboard analytics
CREATE INDEX idx_calls_outcome ON calls(outcome);
CREATE INDEX idx_calls_intent ON calls(intent);

-- Real-time lookup during calls
CREATE INDEX idx_calls_sip_call_id ON calls(sip_call_id);

-- FAQ fuzzy search
CREATE INDEX idx_faq_question_trgm ON faq_entries USING gin (question gin_trgm_ops);
```

### Query Optimization Tips:
- Use EXPLAIN ANALYZE to check query plans
- Add partial indexes for common filters (e.g., unread messages)
- Use connection pooling (already configured)

---

## SCALING PATH

### Phase 1 (50 businesses, 500 calls/day):
- Single PostgreSQL instance
- ~10GB disk, ~500MB RAM
- <100 queries/second

### Phase 2 (500 businesses, 5000 calls/day):
- Same instance (Postgres handles this easily)
- Maybe add read replica for dashboard queries
- ~100GB disk, ~1GB RAM

### Phase 3 (5000+ businesses):
- Primary + multiple read replicas
- Connection pooling via PgBouncer
- Partition call_events table by date

---

## ALTERNATIVES IF THIS FAILS

### If PostgreSQL becomes a bottleneck:
1. **Add read replicas** for dashboard queries
2. **Partition large tables** (call_events by month)
3. **Upgrade VPS** (more CPU/RAM)
4. **Migrate to managed Postgres** (AWS RDS, DigitalOcean) if ops burden too high

### If we need more flexibility:
- Add Redis for caching (FAQ lookups, calendar availability)
- Use object storage (S3) for call recordings (not in DB)

---

## REFERENCES
- PostgreSQL docs: https://www.postgresql.org/docs/15/
- pg library (Node.js): https://node-postgres.com/
- Backend architecture skill: `/home/node/.openclaw/workspace/skills/backend-architecture/SKILL.md`
