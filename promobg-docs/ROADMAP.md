# PromoBG Implementation Roadmap

**Last Updated:** 2026-02-15  
**Current Status:** Phase 1 in progress (Standardization fixes applied, 802 products updated)

---

## Phase 0: COMPLETED ✓

### What We Did
- Analyzed barcode coverage (only 4 products match across all 3 stores via barcode)
- Built initial cross-store matching pipeline (3-phase)
- Ran end-to-end matching: **90 matched products** initially
- Applied standardization fixes: **802 products updated**
- Re-ran matching: **2,346 matched products** (26x improvement!)
- Identified data quality issues per store

### Key Findings
| Store | Products | Brand Coverage | Quantity Coverage | Critical Issues |
|-------|----------|----------------|-------------------|-----------------|
| Kaufland | 3,293 | 68% | 46% | Unit field has descriptions |
| Lidl | 1,540 | 37% | 25% | **HTML in unit field** |
| Billa | 831 | 35% (was 9%) | 53% | **"King оферта -" prefixes** |

### Deliverables Completed
- [x] `cross_store_matcher.py` - Working 3-phase pipeline
- [x] Standardization module (`brand_extractor.py`, `quantity_parser.py`, `schema.py`)
- [x] Database schema with `cross_store_matches` table
- [x] 2,346 cross-store matches (68 high-quality, 2,278 needs review)

---

## Phase 1: Standardize Scrapers (IN PROGRESS)

**Goal:** Every scraper outputs consistent `StandardProduct` schema

**Timeline:** Week 1-2

### Tasks

#### 1.1 Create Standard Product Schema Module
```python
# standardization/schema.py
from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional
from decimal import Decimal

@dataclass
class StandardProduct:
    """
    Standardized product format that ALL scrapers must output.
    """
    # Identity
    store: str  # "Kaufland" | "Lidl" | "Billa"
    store_product_id: str  # Store's native ID
    
    # Core attributes
    name: str  # Clean display name
    normalized_name: str  # For matching (lowercase, no special chars)
    brand: Optional[str] = None
    
    # Quantity (normalized to base units)
    quantity_value: Optional[float] = None  # e.g., 500
    quantity_unit: Optional[str] = None     # "ml" | "g" | "kg" | "l" | "pcs"
    
    # Category
    category_code: Optional[str] = None  # GS1 GPC code
    category_name: Optional[str] = None  # Human-readable
    
    # Price
    price: Optional[Decimal] = None
    old_price: Optional[Decimal] = None
    currency: str = "BGN"
    
    # Availability
    valid_from: Optional[date] = None
    valid_to: Optional[date] = None
    
    # Metadata
    image_url: Optional[str] = None
    is_available: bool = True
    is_house_brand: bool = False
    
    # Tracking
    scraped_at: datetime = field(default_factory=datetime.utcnow)
    source_url: Optional[str] = None
    
    # Raw data (for debugging)
    raw_data: Optional[dict] = None
```

**Deliverable:** `standardization/schema.py`

---

#### 1.2 Build Brand Extractor
```python
# standardization/brand_extractor.py

KNOWN_BRANDS = {
    # International
    'Coca-Cola', 'Pepsi', 'Fanta', 'Sprite', 'Nestlé', 'Nescafé', 'Danone',
    'Milka', 'Oreo', 'Ferrero', 'Nutella', 'Kinder', 'Lindt', 'Lavazza', 
    'Jacobs', 'Heinz', 'Barilla', 'Knorr', 'Pringles', 'Haribo',
    'Palmolive', 'Colgate', 'Nivea', 'Dove', 'Ariel', 'Persil', 'Finish',
    
    # Bulgarian
    'Верея', 'Елена', 'Olympus', 'Калиакра', 'Престиж', 'Тандем', 'Перелик',
    'Деликатес Житница', 'Българска Ферма', 'Родопско', 'Мираж', 'Роден край',
    
    # House brands - Kaufland
    'K-Classic', 'K-Bio', 'Exquisit', 'BRIO', "LIV&BO", 'OYANDA', 'Livarno',
    
    # House brands - Lidl
    'Pilos', 'Milbona', 'Solevita', 'Cien', 'Silvercrest', 'Parkside', 
    'Esmara', 'Clever', 'S-Budget', 'Lupilu', 'CRIVIT',
    
    # House brands - Billa
    'BILLA', 'La Provincia', "Cammino D'oro", 'Born Winner', 'Nucrema',
    
    # Other common
    'Hochland', 'Philadelphia', 'Jogobella', 'William Peel', 
    'ЕКО МЕС', 'КФМ',
}

def extract_brand(name: str) -> Optional[str]:
    """Extract brand from product name using known brands dictionary."""
    # Implementation

def is_house_brand(brand: str) -> bool:
    """Check if brand is a store house brand."""
    # Implementation
```

**Deliverable:** `standardization/brand_extractor.py`

---

#### 1.3 Build Quantity Parser
```python
# standardization/quantity_parser.py
import re
from typing import Optional, Tuple

QUANTITY_PATTERNS = [
    # Multipack: "2 x 250 ml", "3х400г"
    (r'(\d+)\s*[xх×]\s*(\d+(?:[.,]\d+)?)\s*(ml|мл|l|л|g|г|kg|кг)', 'multipack'),
    # Simple: "500 ml", "1.5 л"
    (r'(\d+(?:[.,]\d+)?)\s*(ml|мл|l|л|g|г|kg|кг)', 'simple'),
    # Weight in grams (Bulgarian): "400 г"
    (r'(\d{2,4})\s*г\b', 'grams'),
]

def parse_quantity(text: str) -> Tuple[Optional[float], Optional[str]]:
    """
    Parse quantity from text.
    Returns: (value_in_base_units, base_unit)
    Base units: ml for liquids, g for solids
    """
    # Implementation with unit normalization

def normalize_unit(unit: str) -> str:
    """Normalize Bulgarian units to standard."""
    unit_map = {
        'мл': 'ml', 'ml': 'ml',
        'л': 'ml', 'l': 'ml',
        'г': 'g', 'g': 'g',
        'кг': 'g', 'kg': 'g',
    }
    return unit_map.get(unit.lower(), unit.lower())
```

**Deliverable:** `standardization/quantity_parser.py`

---

#### 1.4 Build Name Normalizer
```python
# standardization/name_normalizer.py

PROMO_PREFIXES = [
    r'^King оферта\s*[-–—]\s*',
    r'^Само с Billa (?:Card|App)\s*[-–—]\s*',
    r'^Супер цена\s*[-–—]\s*',
    r'^Сега в Billa\s*[-–—]\s*',
    r'^Онлайн оферта\s*[-–—]\s*',
]

def clean_name(name: str, store: Optional[str] = None) -> str:
    """
    Clean product name:
    1. Strip HTML tags
    2. Strip promo prefixes (store-specific)
    3. Normalize whitespace
    4. Remove extra descriptors
    """
    # Implementation

def normalize_name(name: str) -> str:
    """
    Create normalized version for matching:
    - Lowercase
    - Remove special characters
    - Normalize whitespace
    """
    # Implementation
```

**Deliverable:** `standardization/name_normalizer.py`

---

#### 1.5 Create Scraper Base Class
```python
# scrapers/base.py
from abc import ABC, abstractmethod
from typing import List, Iterator
from standardization.schema import StandardProduct

class BaseScraper(ABC):
    """Base class for all store scrapers."""
    
    STORE_NAME: str
    
    @abstractmethod
    def scrape(self) -> Iterator[StandardProduct]:
        """Yield standardized products."""
        pass
    
    @abstractmethod
    def fetch_raw(self) -> List[dict]:
        """Fetch raw data from store API/website."""
        pass
    
    def transform(self, raw: dict) -> StandardProduct:
        """Transform raw data to StandardProduct."""
        # Default implementation using standardization modules
        pass
```

**Deliverable:** `scrapers/base.py`

---

#### 1.6 Update Each Scraper

##### Lidl Scraper Fixes
```python
# Fix: Strip HTML from unit field
def extract_quantity(raw_product: dict) -> Tuple[float, str]:
    unit_text = raw_product.get('unit', '')
    # Strip HTML: <ul><li>250 ml</li></ul> → "250 ml"
    unit_text = re.sub(r'<[^>]+>', ' ', unit_text)
    return parse_quantity(unit_text)
```

##### Billa Scraper Fixes
```python
# Fix: Strip promo prefixes and extract brands
def clean_billa_name(raw_name: str) -> str:
    # Remove "King оферта -", "Само с Billa Card -", etc.
    for pattern in PROMO_PREFIXES:
        raw_name = re.sub(pattern, '', raw_name, flags=re.IGNORECASE)
    return raw_name.strip()

def transform_billa_product(raw: dict) -> StandardProduct:
    name = clean_billa_name(raw['name'])
    brand = extract_brand(name)  # Try to extract from cleaned name
    # ... rest of transformation
```

**Deliverables:**
- `scrapers/kaufland.py` (refactored)
- `scrapers/lidl.py` (with HTML fix)
- `scrapers/billa.py` (with prefix stripping + brand extraction)

---

#### 1.7 Apply Standardization to Existing Database
```python
# scripts/apply_standardization.py

def apply_fixes_to_database():
    """
    One-time script to fix existing data:
    1. Strip HTML from Lidl units
    2. Strip prefixes from Billa names
    3. Extract brands from names
    4. Re-parse quantities
    """
    pass
```

**Deliverable:** `scripts/apply_standardization.py`  
**Status:** ✅ COMPLETED - 802 products updated

---

## Phase 2: Category Classification

**Goal:** Categorize all products using GS1 GPC taxonomy

**Timeline:** Week 3

### 2.1 Build GS1 GPC Taxonomy Mapping
```python
# data/gs1_gpc_taxonomy.json
{
  "10000000": {
    "name": "Food/Beverage/Tobacco",
    "children": {
      "10100000": {
        "name": "Produce",
        "children": {
          "10101500": "Fresh fruits",
          "10101600": "Fresh vegetables"
        }
      }
    }
  }
}
```

**Deliverable:** `data/gs1_gpc_taxonomy.json`

---

### 2.2 Train Category Classifier
```python
# standardization/category_classifier.py
from sentence_transformers import SentenceTransformer
import numpy as np

class CategoryClassifier:
    """
    Bulgarian-aware product category classifier.
    Uses paraphrase-multilingual-MiniLM-L12-v2 for embeddings.
    """
    
    MODEL_NAME = 'paraphrase-multilingual-MiniLM-L12-v2'
    
    def __init__(self):
        self.model = SentenceTransformer(self.MODEL_NAME)
        # Load category embeddings (pre-computed)
        self.category_embeddings = self._load_category_embeddings()
    
    def classify(self, product: StandardProduct) -> str:
        """Return GS1 GPC category code."""
        text = f"{product.brand} {product.name}"
        embedding = self.model.encode(text)
        # Find closest category
        similarities = cosine_similarity(embedding, self.category_embeddings)
        top_category = np.argmax(similarities)
        return top_category
```

**Deliverable:** `standardization/category_classifier.py`

---

### 2.3 Category Assignment Pipeline
```python
# scripts/assign_categories.py

def assign_categories_to_all_products():
    """Batch classify all products and update database."""
    classifier = CategoryClassifier()
    
    for product in get_uncategorized_products():
        category_code = classifier.classify(product)
        update_product_category(product.id, category_code)
```

**Deliverable:** `scripts/assign_categories.py`

---

## Phase 3: Improved Matching Pipeline

**Goal:** Increase high-quality matches from 68 to 500+

**Timeline:** Week 4

### 3.1 Implement Category Blocking
```python
# matching/pipeline.py

def get_match_candidates(product: StandardProduct, all_products: List[StandardProduct]):
    """Only compare products in the same category."""
    return [p for p in all_products 
            if p.category_code == product.category_code 
            and p.store != product.store]
```

**Deliverable:** `matching/pipeline.py`

---

### 3.2 Add House Brand Rules
```python
HOUSE_BRAND_MAPPING = {
    # Milk
    ('Kaufland', 'K-Classic'): [('Lidl', 'Pilos'), ('Billa', 'BILLA')],
    ('Lidl', 'Pilos'): [('Kaufland', 'K-Classic'), ('Billa', 'BILLA')],
    
    # Cheese
    ('Kaufland', 'Exquisit'): [('Lidl', 'Milbona')],
    ('Lidl', 'Milbona'): [('Kaufland', 'Exquisit')],
}

def is_comparable_house_brand(product1, product2) -> bool:
    """Check if two house brands are comparable."""
    # Implementation
```

**Deliverable:** Update `matching/pipeline.py`

---

### 3.3 Lower Thresholds with Confidence Tiers
```python
MATCH_THRESHOLDS = {
    'exact': {'name_sim': 0.95, 'brand_required': True, 'confidence': 0.95},
    'brand_fuzzy': {'name_sim': 0.80, 'brand_required': True, 'confidence': 0.80},
    'house_comparable': {'name_sim': 0.85, 'house_brand': True, 'confidence': 0.70},
    'embedding_only': {'name_sim': 0.75, 'confidence': 0.60},
}

def calculate_match_confidence(match_type: str, name_similarity: float, 
                               brand_match: bool) -> float:
    """Calculate final confidence score."""
    # Implementation
```

**Deliverable:** `matching/confidence.py`

---

## Phase 4: Price Normalization & API

**Goal:** Enable meaningful price comparison via API

**Timeline:** Week 4-5

### 4.1 Calculate Price Per Unit
```python
# standardization/price_normalizer.py
from decimal import Decimal

def calculate_price_per_unit(price: Decimal, quantity: float, unit: str) -> Optional[Decimal]:
    """
    Calculate price per 100ml or 100g for fair comparison.
    """
    if not quantity or not unit:
        return None
    
    base_qty = normalize_to_base(quantity, unit)
    
    if unit in ('ml', 'мл', 'l', 'л'):
        return (price / Decimal(base_qty)) * 100  # per 100ml
    elif unit in ('g', 'г', 'kg', 'кг'):
        return (price / Decimal(base_qty)) * 100  # per 100g
    else:
        return None
```

**Deliverable:** `standardization/price_normalizer.py`

---

### 4.2 Build Comparison API
```python
# api/main.py
from fastapi import FastAPI, Query
from typing import List, Optional

app = FastAPI(title="PromoBG API", version="1.0.0")

@app.get("/api/v1/products/search")
def search_products(
    q: str = Query(..., description="Search query"),
    category: Optional[str] = None,
    store: Optional[str] = None,
    limit: int = 20
):
    """Search products with optional filters."""
    pass

@app.get("/api/v1/products/{product_id}/comparisons")
def get_product_comparisons(product_id: int):
    """
    Return comparison data for a product:
    - Exact matches (same brand, same size)
    - Similar products (house brand equivalents)
    - Other sizes (same product, different quantity)
    """
    return {
        "product": {...},
        "exact_matches": [...],  # Same brand, compatible qty
        "similar_products": [...],  # House brand equivalents
        "other_sizes": [...],  # Same product, different qty
    }

@app.get("/api/v1/categories")
def list_categories():
    """Return GS1 GPC categories."""
    pass

@app.get("/api/v1/categories/{category_id}/products")
def get_category_products(
    category_id: str,
    store: Optional[str] = None,
    sort_by: str = "price_per_unit"  # "price" | "price_per_unit" | "name"
):
    """Get all products in a category with optional filtering."""
    pass
```

**Deliverable:** `api/main.py`

---

## Phase 5: Frontend MVP

**Goal:** Simple, functional UI for price comparison

**Timeline:** Week 5-6

### 5.1 Design Wireframes

**Home Page:**
```
+----------------------------------------------------------+
|  PromoBG - Сравни цените на промоциите                   |
+----------------------------------------------------------+
|  [🔍 Търси продукт...                    ] [Търси]      |
+----------------------------------------------------------+
|  Популярни категории:                                    |
|  [🥛 Мляко] [🧀 Сирене] [🍖 Месо] [🍺 Бира] ...        |
+----------------------------------------------------------+
```

**Product Comparison Page:**
```
+----------------------------------------------------------+
|  Coca-Cola 2л                                           |
|  Намерено в 3 магазина                                  |
+----------------------------------------------------------+
|  🟢 Съвпада напълно (един и същи продукт)               |
|  ┌─────────────┬─────────────┬─────────────┐            |
|  │  Kaufland   │    Lidl     │    Billa    │            |
|  │  3.49 лв    │   3.29 лв   │   3.59 лв   │            |
|  │  0.17/100мл │  0.16/100мл │  0.18/100мл │            |
|  └─────────────┴─────────────┴─────────────┘            |
+----------------------------------------------------------+
|  🟡 Сравними продукти (собствени марки)                 |
|  ┌─────────────┬─────────────┬─────────────┐            |
|  │ K-Classic   │   Pilos     │    BILLA    │            |
|  │  2.49 лв    │   2.39 лв   │   2.59 лв   │            |
|  └─────────────┴─────────────┴─────────────┘            |
+----------------------------------------------------------+
|  🔘 Други размери                                       |
|  ┌─────────────┬─────────────┬─────────────┐            |
|  │  500мл      │    1л       │    2.5л     │            |
|  │  1.19 лв    │   1.99 лв   │   3.99 лв   │            |
|  └─────────────┴─────────────┴─────────────┘            |
+----------------------------------------------------------+
```

**Deliverable:** Wireframes in `design/wireframes/`

---

### 5.2 Build Frontend
```javascript
// frontend/src/components/ProductComparison.jsx

function ProductComparison({ productId }) {
  const { data } = useQuery(['comparisons', productId], fetchComparisons);
  
  return (
    <div className="product-comparison">
      <h1>{data.product.name}</h1>
      
      <MatchSection 
        title="🟢 Съвпада напълно" 
        products={data.exact_matches}
        highlightBest={true}
      />
      
      <MatchSection 
        title="🟡 Сравними продукти"
        subtitle="Собствени марки на магазините"
        products={data.similar_products}
      />
      
      <MatchSection 
        title="🔘 Други размери"
        products={data.other_sizes}
      />
    </div>
  );
}
```

**Deliverable:** `frontend/` React/Vue app

---

## Appendix A: Database Schema

```sql
-- Core products table
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    store TEXT NOT NULL,  -- "Kaufland" | "Lidl" | "Billa"
    store_product_id TEXT NOT NULL,
    name TEXT NOT NULL,
    normalized_name TEXT NOT NULL,
    brand TEXT,
    quantity REAL,
    unit TEXT,  -- "ml" | "g" | "kg" | "l" | "pcs"
    category_code TEXT,  -- GS1 GPC code
    category_name TEXT,
    price REAL,
    old_price REAL,
    price_per_100ml REAL,
    price_per_100g REAL,
    valid_from DATE,
    valid_to DATE,
    image_url TEXT,
    is_house_brand BOOLEAN DEFAULT FALSE,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    raw_data JSON,
    UNIQUE(store, store_product_id)
);

-- Cross-store matches
CREATE TABLE cross_store_matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    canonical_product_id INTEGER,
    kaufland_product_id INTEGER,
    lidl_product_id INTEGER,
    billa_product_id INTEGER,
    match_type TEXT NOT NULL,  -- "exact" | "brand_fuzzy" | "house_comparable" | "embedding"
    confidence REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (canonical_product_id) REFERENCES products(id),
    FOREIGN KEY (kaufland_product_id) REFERENCES products(id),
    FOREIGN KEY (lidl_product_id) REFERENCES products(id),
    FOREIGN KEY (billa_product_id) REFERENCES products(id)
);

-- Price history
CREATE TABLE price_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    price REAL NOT NULL,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- Indexes
CREATE INDEX idx_products_store ON products(store);
CREATE INDEX idx_products_brand ON products(brand);
CREATE INDEX idx_products_category ON products(category_code);
CREATE INDEX idx_products_normalized_name ON products(normalized_name);
CREATE INDEX idx_matches_canonical ON cross_store_matches(canonical_product_id);
CREATE INDEX idx_matches_confidence ON cross_store_matches(confidence);
```

---

## Appendix B: File Structure

```
promo_products/
├── repo/
│   ├── scrapers/
│   │   ├── base.py              # Base scraper class
│   │   ├── kaufland.py          # Kaufland scraper
│   │   ├── lidl.py              # Lidl scraper
│   │   └── billa.py             # Billa scraper
│   ├── standardization/
│   │   ├── __init__.py
│   │   ├── schema.py            # StandardProduct dataclass
│   │   ├── brand_extractor.py   # Brand extraction
│   │   ├── quantity_parser.py   # Quantity parsing
│   │   ├── name_normalizer.py   # Name cleaning
│   │   ├── category_classifier.py  # GS1 GPC classification
│   │   └── price_normalizer.py  # Price per unit calculation
│   ├── matching/
│   │   ├── __init__.py
│   │   ├── pipeline.py          # Main matching pipeline
│   │   ├── confidence.py        # Confidence calculation
│   │   └── house_brands.py      # House brand mapping rules
│   ├── api/
│   │   ├── main.py              # FastAPI app
│   │   └── models.py            # Pydantic models
│   ├── scripts/
│   │   ├── scrape_all.py        # Run all scrapers
│   │   ├── apply_standardization.py  # Fix existing data
│   │   ├── assign_categories.py # Batch categorize
│   │   └── run_matching.py      # Run matching pipeline
│   ├── data/
│   │   ├── promobg.db           # SQLite database
│   │   └── gs1_gpc_taxonomy.json # Category taxonomy
│   └── docs/
│       ├── ARCHITECTURE.md      # This doc
│       └── ROADMAP.md           # Implementation plan
└── frontend/                     # React/Vue app (Phase 5)
```

---

## Summary: Next Actions (Ready to Start)

### Immediate (This Week)
1. ✅ **COMPLETED:** Apply standardization fixes to existing database
2. **NEXT:** Create `standardization/` module with schema, brand_extractor, quantity_parser
3. **NEXT:** Refactor Lidl scraper to strip HTML from unit field
4. **NEXT:** Refactor Billa scraper to strip promo prefixes

### Week 2
5. Build category classifier using GS1 GPC taxonomy
6. Categorize all existing products
7. Update matching pipeline with category blocking

### Week 3-4
8. Build comparison API
9. Calculate price per unit for all products
10. Deploy MVP frontend

**Current Status:** Phase 1 in progress. 802 products standardized, 2,346 matches found (need quality review).

**Blockers:** None. Ready to proceed with Phase 1 completion.
