---
name: backend-architecture
description: "Database design and data pipeline rules. Use when designing data models, schemas, APIs, or data pipelines."
user-invocable: false
---

# Backend Architecture Guidelines

Rules for any system that stores, transforms, or serves data. Prevents the most common (and expensive) AI-agent mistakes.

## Triggers
- Designing a database schema or data model
- Building a scraper, ETL pipeline, or data ingestion system
- Designing an API
- Debugging data quality issues (duplicates, nulls, inconsistencies)

---

## 1. DATABASE DESIGN

### Schema First, Code Never
Write the full schema (tables, fields, types, constraints, relationships, indexes, migration SQL) BEFORE any code.

### Normalization
Store each fact exactly once. Separate entities into tables. Use foreign keys.
```
BAD:  One "products" table with store name, logo, category name repeated per row
GOOD: products, stores, categories, prices as separate tables with FKs
```

### Required Constraints (EVERY table)
```sql
CREATE TABLE products (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    category_id TEXT NOT NULL REFERENCES categories(id),
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE prices (
    id          TEXT PRIMARY KEY,
    product_id  TEXT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    store_id    TEXT NOT NULL REFERENCES stores(id),
    price       REAL NOT NULL CHECK (price > 0),
    scraped_at  TIMESTAMP NOT NULL,
    UNIQUE(product_id, store_id, date(scraped_at))  -- Prevents duplicates
);

CREATE INDEX idx_prices_product ON prices(product_id);
```

**Every table checklist:**
- [ ] Primary key
- [ ] NOT NULL on required fields
- [ ] Foreign keys with ON DELETE behavior
- [ ] CHECK constraints on value ranges
- [ ] UNIQUE constraints to prevent duplicates
- [ ] Indexes on query columns
- [ ] created_at / updated_at timestamps

### Naming Conventions
Tables: plural snake_case (`products`). Columns: singular (`product_id`). Booleans: `is_`/`has_` prefix. Timestamps: `_at` suffix. FKs: `{table_singular}_id`.

### SQLite Specifics
```sql
PRAGMA foreign_keys = ON;   -- OFF by default!
PRAGMA journal_mode = WAL;  -- Concurrent reads
```

---

## 2. DATA PIPELINE: THREE LAYERS

```
RAW (source data, never modified, timestamped)
  ↓ Transform + Validate
CLEANED (normalized, deduplicated, constraints enforced)
  ↓ Serve
SERVED (API response / JSON export, optimized for queries)
```

**Anti-pattern:** Scraper outputs directly consumed by frontend (skipping CLEANED layer). This is what flat JSON files produce — no validation, no dedup.

### Scraper = Pure Function
Scraper does: fetch → parse → validate → return list. Scraper does NOT: write to DB, deduplicate, compare prices, send notifications. Those are separate layers.

### Product Matching (for price comparison)
Matching is a **separate, testable module** with explicit rules:
1. Exact barcode/EAN (100% confidence)
2. Exact normalized name (95%)
3. Fuzzy name match >85% similarity (70-85%)
4. Manual mapping table (100%)
5. Unmatched → flag for review

Build a test fixture of 50+ known matches and verify accuracy before relying on automated matching.

### Idempotent Operations
Running the same operation twice = same result. Use upserts:
```sql
INSERT INTO prices (...) VALUES (...)
ON CONFLICT (product_id, store_id, date(scraped_at))
DO UPDATE SET price = excluded.price, updated_at = datetime('now')
```

---

## 3. API DESIGN

- Consistent response envelope: `{"data": [...], "meta": {"total", "page", "per_page"}, "errors": null}`
- Always paginate list endpoints (default 50, max 200)
- Frontend receives ready-to-render data — frontend NEVER filters, sorts, or computes
- Error responses: `{"errors": [{"code": "NOT_FOUND", "message": "..."}]}`

---

## 4. ERROR HANDLING

- **External calls:** timeout (30s) + retry (3x) + exponential backoff. Handle 429 specifically.
- **Database writes:** Wrap multi-step writes in transactions. If any step fails, all roll back.
- **Validation:** Validate at every boundary. Log and skip invalid records, don't crash the pipeline.

---

## 5. ANTI-PATTERNS

| Anti-Pattern | Fix |
|-------------|-----|
| Flat JSON as database | SQLite from day 1 |
| Schema per scraper | One schema, all scrapers conform |
| String concat in SQL | Parameterized queries always |
| No unique constraints | UNIQUE + upsert |
| Frontend does processing | API returns ready data |
| Scraper writes to output directly | Three-layer: raw → cleaned → served |
| No error handling on fetch | Retry + backoff + skip on failure |
| Hardcoded URLs/paths | Config file / env vars |
| No timestamps | Always: scraped_at, created_at, updated_at |
| No migrations | Version the schema with migration files |

---

## 6. CHECKLIST

### Data Model
- [ ] Every entity with fields, types, constraints
- [ ] Foreign keys defined
- [ ] UNIQUE constraints prevent duplicates
- [ ] Indexes on query columns
- [ ] Timestamps on every table
- [ ] Migration SQL written

### Pipeline
- [ ] Three-layer: raw → cleaned → served
- [ ] Scrapers are pure functions
- [ ] Matching is a separate component
- [ ] Operations are idempotent
- [ ] Validation at every boundary

### API
- [ ] Consistent envelope
- [ ] Pagination on list endpoints
- [ ] Frontend receives ready data

### Error Handling
- [ ] External calls: timeout + retry + backoff
- [ ] DB writes use transactions
- [ ] Failures logged, not swallowed
