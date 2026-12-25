-- Phase 3. Run in a fresh project database. The loader owns the transaction.
-- One historical advertisement. Unknown bedrooms remain NULL.
CREATE TABLE IF NOT EXISTS properties (
    property_id INTEGER PRIMARY KEY,
    city TEXT NOT NULL,
    asking_price_inr NUMERIC(16, 2) NOT NULL CHECK (asking_price_inr > 0),
    area_sqft NUMERIC(12, 2) CHECK (area_sqft > 0),
    bhk INTEGER CHECK (bhk > 0)
);

CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    signup_date DATE NOT NULL,
    preferred_city TEXT NOT NULL,
    device_type TEXT NOT NULL CHECK (device_type IN ('mobile', 'desktop')),
    budget_inr INTEGER NOT NULL CHECK (budget_inr > 0),
    preferred_bhk INTEGER NOT NULL CHECK (preferred_bhk > 0)
);

CREATE TABLE IF NOT EXISTS activity_events (
    event_id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users (user_id),
    property_id INTEGER REFERENCES properties (property_id),
    session_id INTEGER NOT NULL,
    event_type TEXT NOT NULL CHECK (event_type IN
        ('search', 'property_view', 'shortlist', 'contact_seller')),
    event_timestamp TIMESTAMPTZ NOT NULL,
    CHECK ((event_type = 'search') = (property_id IS NULL)),
    UNIQUE (user_id, property_id, event_timestamp)
);

-- Match the event without adding a sixth column. Python also checks its type.
CREATE TABLE IF NOT EXISTS leads (
    lead_id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users (user_id),
    property_id INTEGER NOT NULL REFERENCES properties (property_id),
    lead_timestamp TIMESTAMPTZ NOT NULL,
    lead_status TEXT NOT NULL CHECK (lead_status IN ('qualified', 'unqualified', 'pending')),
    UNIQUE (user_id, property_id, lead_timestamp),
    FOREIGN KEY (user_id, property_id, lead_timestamp)
        REFERENCES activity_events (user_id, property_id, event_timestamp)
);

-- Sellers pay for visibility. Never count failed charges as receipts.
CREATE TABLE IF NOT EXISTS payments (
    payment_id INTEGER PRIMARY KEY,
    property_id INTEGER NOT NULL REFERENCES properties (property_id),
    plan_type TEXT NOT NULL,
    amount_inr NUMERIC(12, 2) NOT NULL,
    payment_date DATE NOT NULL,
    payment_status TEXT NOT NULL CHECK (payment_status IN ('success', 'failed')),
    CHECK ((plan_type = 'featured' AND amount_inr = 999)
        OR (plan_type = 'spotlight' AND amount_inr = 1999))
);
