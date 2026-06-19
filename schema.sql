CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE categories (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  name TEXT NOT NULL UNIQUE,
  color TEXT DEFAULT '#7c3aed',
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE items (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  title TEXT NOT NULL,
  image_url TEXT,
  product_url TEXT,
  price DECIMAL(10,2) NOT NULL DEFAULT 0,
  need_level INTEGER NOT NULL CHECK (need_level BETWEEN 1 AND 10),
  want_level INTEGER NOT NULL CHECK (want_level BETWEEN 1 AND 10),
  category_id UUID REFERENCES categories(id) ON DELETE SET NULL,
  notes TEXT,
  purchased BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_items_category ON items(category_id);
CREATE INDEX idx_items_purchased ON items(purchased);

-- Seed default categories
INSERT INTO categories (name, color) VALUES
  ('Electronics', '#7c3aed'),
  ('Clothing', '#a855f7'),
  ('Home', '#c084fc'),
  ('Books', '#8b5cf6'),
  ('Other', '#a78bfa')
ON CONFLICT (name) DO NOTHING;
