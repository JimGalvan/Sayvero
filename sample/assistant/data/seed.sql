-- Schema and seed data for the sample assistant's database.
--
-- Replace this file with your own schema and the rest of the sample follows:
-- the analyst subagent discovers the schema at runtime via introspect_schema
-- and records it in its own memory, so nothing downstream hardcodes these
-- table names.
--
-- Rebuild the database at any time with:  uv run python scripts/init_db.py

DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS reps;

CREATE TABLE reps (
    id    INTEGER PRIMARY KEY,
    name  TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);

CREATE TABLE customers (
    id          INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    email       TEXT NOT NULL UNIQUE,
    company     TEXT,
    city        TEXT,
    country     TEXT,
    plan        TEXT,
    signup_date TEXT,
    rep_id      INTEGER REFERENCES reps(id)
);

CREATE TABLE products (
    id         INTEGER PRIMARY KEY,
    sku        TEXT NOT NULL UNIQUE,
    name       TEXT NOT NULL,
    category   TEXT NOT NULL,
    unit_price REAL NOT NULL
);

CREATE TABLE orders (
    id          INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    ordered_at  TEXT NOT NULL,
    status      TEXT NOT NULL
);

CREATE TABLE order_items (
    id         INTEGER PRIMARY KEY,
    order_id   INTEGER NOT NULL REFERENCES orders(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity   INTEGER NOT NULL,
    unit_price REAL NOT NULL
);

INSERT INTO reps (id, name, email) VALUES
    (1, 'Alex Rivera',  'alex.rivera@example.com'),
    (2, 'Priya Nair',   'priya.nair@example.com'),
    (3, 'Tom Okafor',   'tom.okafor@example.com');

INSERT INTO customers (id, name, email, company, city, country, plan, signup_date, rep_id) VALUES
    (1,  'Dana Whitfield', 'dana@northwind.example',   'Northwind Analytics', 'Chicago',   'USA',     'growth',     '2024-02-11', 1),
    (2,  'Marcus Bell',    'marcus@lumenlabs.example', 'Lumen Labs',          'Austin',    'USA',     'starter',    '2024-05-03', 1),
    (3,  'Sofia Duarte',   'sofia@vertigo.example',    'Vertigo Media',       'Lisbon',    'Portugal','enterprise', '2023-09-19', 1),
    (4,  'Hiro Tanaka',    'hiro@kitefoundry.example', 'Kite Foundry',        'Osaka',     'Japan',   'growth',     '2024-07-22', 1),
    (5,  'Amara Osei',     'amara@brightsill.example', 'Brightsill',          'Accra',     'Ghana',   'starter',    '2025-01-14', 1),
    (6,  'Elena Vasquez',  'elena@cobaltco.example',   'Cobalt & Co',         'Madrid',    'Spain',   'growth',     '2024-03-30', 2),
    (7,  'Piotr Nowak',    'piotr@arcwell.example',    'Arcwell Systems',     'Krakow',    'Poland',  'enterprise', '2023-11-08', 2),
    (8,  'Grace Lin',      'grace@tidalpoint.example', 'Tidalpoint',          'Singapore', 'Singapore','growth',    '2024-09-01', 2),
    (9,  'Omar Haddad',    'omar@sandriver.example',   'Sand River Group',    'Dubai',     'UAE',     'starter',    '2025-02-27', 3),
    (10, 'Freya Lindqvist','freya@nordhaus.example',   'Nordhaus',            'Stockholm', 'Sweden',  'enterprise', '2023-06-15', 3),
    (11, 'Rafael Costa',   'rafael@praiatech.example', 'Praia Tech',          'Recife',    'Brazil',  'growth',     '2024-12-05', 3),
    (12, 'Nina Abbas',     'nina@halcyon.example',     'Halcyon Partners',    'Toronto',   'Canada',  'starter',    '2025-04-18', 3);

INSERT INTO products (id, sku, name, category, unit_price) VALUES
    (1,  'SEA-001', 'Seat License',            'licensing', 49.00),
    (2,  'SEA-010', 'Seat License (10-pack)',  'licensing', 450.00),
    (3,  'API-001', 'API Call Bundle (100k)',  'usage',     120.00),
    (4,  'API-005', 'API Call Bundle (500k)',  'usage',     540.00),
    (5,  'STO-100', 'Storage Add-on (100GB)',  'usage',     30.00),
    (6,  'SUP-STD', 'Standard Support',        'support',   200.00),
    (7,  'SUP-PRI', 'Priority Support',        'support',   750.00),
    (8,  'ONB-BAS', 'Onboarding (Basic)',      'services',  1500.00),
    (9,  'ONB-ENT', 'Onboarding (Enterprise)', 'services',  6000.00),
    (10, 'TRN-WKS', 'Training Workshop',       'services',  2200.00);

INSERT INTO orders (id, customer_id, ordered_at, status) VALUES
    (1,  1,  '2025-01-09', 'paid'), (2,  1,  '2025-04-02', 'paid'),
    (3,  2,  '2025-02-18', 'paid'), (4,  3,  '2024-10-07', 'paid'),
    (5,  3,  '2025-03-11', 'paid'), (6,  3,  '2025-06-24', 'paid'),
    (7,  4,  '2025-01-30', 'paid'), (8,  5,  '2025-03-05', 'paid'),
    (9,  6,  '2025-02-02', 'paid'), (10, 7,  '2024-12-12', 'paid'),
    (11, 7,  '2025-05-19', 'paid'), (12, 8,  '2025-04-28', 'paid'),
    (13, 9,  '2025-05-06', 'paid'), (14, 10, '2024-11-21', 'paid'),
    (15, 10, '2025-06-03', 'paid'), (16, 11, '2025-02-14', 'paid'),
    (17, 12, '2025-05-30', 'pending'), (18, 2, '2025-06-17', 'pending');

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
    (1,  2,  2,  450.00), (1,  6,  1,  200.00),
    (2,  3,  3,  120.00), (2,  5,  4,   30.00),
    (3,  1,  6,   49.00), (3,  6,  1,  200.00),
    (4,  9,  1, 6000.00), (4,  7,  1,  750.00),
    (5,  4,  2,  540.00), (5,  5,  10,  30.00),
    (6,  10, 1, 2200.00), (6,  2,  4,  450.00),
    (7,  2,  1,  450.00), (7,  3,  2,  120.00),
    (8,  1,  3,   49.00), (8,  5,  2,   30.00),
    (9,  8,  1, 1500.00), (9,  6,  1,  200.00),
    (10, 9,  1, 6000.00), (10, 7,  1,  750.00),
    (11, 4,  3,  540.00), (11, 10, 1, 2200.00),
    (12, 2,  3,  450.00), (12, 3,  1,  120.00),
    (13, 1,  4,   49.00), (13, 5,  1,   30.00),
    (14, 9,  1, 6000.00), (14, 10, 2, 2200.00),
    (15, 4,  4,  540.00), (15, 7,  1,  750.00),
    (16, 2,  2,  450.00), (16, 6,  1,  200.00),
    (17, 1,  2,   49.00), (17, 5,  1,   30.00),
    (18, 3,  1,  120.00);
