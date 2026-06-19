# 🎁 Wishlist Manager

A self-hosted, Dockerized wishlist manager with an AI-powered haul optimizer. Track items you want, paste links from AliExpress or Amazon to auto-fill details, and let the knapsack algorithm build the optimal shopping cart for your budget.

**Stack:** React + TypeScript + Tailwind CSS · Python FastAPI · PostgreSQL · MCP Server for AI agents

![Wishlist](/docs/screenshot.png)

---

## ✨ Features

- **Link auto-fill** — Paste an AliExpress or Amazon URL; the scraper extracts the product title and image automatically
- **Need & Want scoring** — Rate each item 1–10 on both need and want axes
- **Haul Builder** — Enter a budget and get the mathematically optimal selection of items (0/1 knapsack DP with `need × 1.5 + want` scoring)
- **Category organization** — Group items into custom categories with color coding
- **Purchase tracking** — Mark items as bought without deleting them
- **AI agent integration** — MCP server lets AI assistants (Claude, GPT, Hermes) read/write your wishlist and run the haul builder
- **Docker Compose** — One-command deployment with PostgreSQL, backend, and frontend
- **Purple + white theme** — Clean, modern UI matching the Life OS design language

---

## 🏗 Architecture

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│   Browser    │────▶│  Nginx (:8081)│────▶│ FastAPI (:3002)│───▶ PostgreSQL (:5436)
│  (React SPA) │     │  (static +    │     │  (REST API)    │
└─────────────┘     │   proxy)      │     └──────────────┘
                    └──────────────┘             │
                          ▲                      │
                          │              ┌───────▼────────┐
                    ┌─────┴──────┐       │   MCP Server    │
                    │ AI Agents   │◀─────│ (wishlist-mcp)  │
                    │ (Claude,    │       └────────────────┘
                    │  Hermes)    │
                    └────────────┘
```

| Component | Port | Technology |
|-----------|------|------------|
| Frontend (Nginx + React) | 8081 | TypeScript, React, Tailwind CSS, TanStack Query |
| Backend API | 3002 | Python, FastAPI, asyncpg |
| Database | 5436 | PostgreSQL 16 |
| MCP Server | stdio | Python, FastMCP |

---

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Git

### 1. Clone and configure

```bash
git clone git@github.com:kalandor122/items.git
cd items
cp .env.example .env
# Edit .env to set POSTGRES_PASSWORD and adjust ports if needed
```

### 2. Start the stack

```bash
docker compose up -d
```

### 3. Open the app

```
http://localhost:8081
```

The database is auto-seeded with 5 default categories (Electronics, Clothing, Home, Books, Other).

### Environment Variables

| Variable | Default | Description |
|-----------|---------|-------------|
| `POSTGRES_USER` | `wishlist` | Database user |
| `POSTGRES_PASSWORD` | — | Database password (**required**) |
| `POSTGRES_DB` | `wishlist` | Database name |
| `POSTGRES_PORT` | `5436` | Host port for PostgreSQL |
| `SERVER_PORT` | `3002` | Host port for the API |
| `CORS_ORIGIN` | `*` | Allowed CORS origins |

---

## 🔧 Development

### Backend (standalone)

```bash
cd server
pip install -r requirements.txt
uvicorn src.main:app --reload --port 3002
```

API docs at http://localhost:3002/docs

### Frontend (standalone)

```bash
cd frontend
npm install
npm run dev
```

Dev server at http://localhost:5173 (proxies `/api` to `localhost:3002`)

### MCP Server

```bash
cd mcp
pip install -e .
```

Configure in your AI agent's MCP settings:

```json
{
  "mcpServers": {
    "wishlist": {
      "command": "wishlist-mcp",
      "env": {
        "POSTGRES_HOST": "localhost",
        "POSTGRES_PORT": "5436",
        "POSTGRES_DB": "wishlist",
        "POSTGRES_USER": "wishlist",
        "POSTGRES_PASSWORD": "your_password"
      }
    }
  }
}
```

#### MCP Tools

| Tool | Description |
|------|-------------|
| `list_items` | List all items (filterable by category/purchased) |
| `get_item` | Get a single item by UUID |
| `create_item` | Add a new item with title, price, need/want levels |
| `update_item` | Update any field of an existing item |
| `delete_item` | Permanently delete an item |
| `list_categories` | List all categories |
| `create_category` | Create a new category |
| `run_haul_builder` | Run the knapsack optimizer with a budget |
| `get_stats` | Get summary statistics |

---

## 📊 Haul Builder Algorithm

The haul builder uses a **0/1 Knapsack Dynamic Programming** solver:

- **Score per item:** `need_level × 1.5 + want_level`
- **Budget** is converted to integer cents for exact arithmetic
- **DP table** finds the maximum total score achievable without exceeding budget
- **Backtracking** recovers the exact subset of items to buy

Need carries 1.5× the weight of want — practical items are prioritized over impulse buys.

---

## 📁 Project Structure

```
items/
├── docker-compose.yml          # Full stack orchestration
├── schema.sql                  # PostgreSQL schema + seed data
├── .env.example                # Environment template
│
├── server/                     # FastAPI backend
│   ├── Dockerfile
│   ├── requirements.txt
│   └── src/
│       ├── main.py             # App entry point, middleware, router mounting
│       ├── config.py           # Environment configuration
│       ├── db.py               # asyncpg connection pool
│       ├── models.py           # Pydantic models for request/response
│       ├── routes/
│       │   ├── items.py        # CRUD + URL scraping
│       │   ├── categories.py   # Category CRUD
│       │   └── haul.py         # Haul builder endpoint
│       └── services/
│           ├── knapsack.py     # 0/1 knapsack DP solver
│           └── scraper.py      # URL scraper (og:title, og:image)
│
├── frontend/                   # React SPA
│   ├── Dockerfile
│   ├── nginx.conf              # Nginx reverse proxy
│   ├── package.json
│   └── src/
│       ├── App.tsx             # Router + sidebar layout
│       ├── pages/
│       │   ├── Wishlist.tsx    # Main wishlist grid
│       │   └── HaulBuilder.tsx # Budget → optimized haul
│       ├── components/
│       │   ├── ItemCard.tsx    # Item display card with edit/delete/buy
│       │   ├── ItemForm.tsx    # Add/edit item modal
│       │   ├── LinkInput.tsx   # URL paste → auto-fill
│       │   ├── CategoryFilter.tsx
│       │   └── ScoreSlider.tsx
│       ├── hooks/
│       ├── api/
│       └── types/
│
└── mcp/                        # AI agent MCP server
    ├── pyproject.toml
    └── wishlist_mcp/
        ├── server.py           # MCP tool definitions
        ├── db.py               # PostgreSQL connection
        └── config.py           # Environment config
```

---

## 🛠 API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Health check |
| `GET` | `/api/items/` | List items (?category_id=, ?purchased=) |
| `POST` | `/api/items/` | Create item |
| `GET` | `/api/items/{id}` | Get item |
| `PATCH` | `/api/items/{id}/` | Update item |
| `DELETE` | `/api/items/{id}/` | Delete item |
| `POST` | `/api/items/scrape/` | Scrape product URL for title + image |
| `GET` | `/api/categories/` | List categories |
| `POST` | `/api/categories/` | Create category |
| `PATCH` | `/api/categories/{id}/` | Update category |
| `DELETE` | `/api/categories/{id}/` | Delete category |
| `POST` | `/api/haul/` | Run haul builder |

---

## 🎨 Design

**Color scheme:** Purple (`#7c3aed`) + white, with warm gray backgrounds and subtle shadows. Inspired by the Life OS design language.

- Sidebar: deep purple (`#purple-900`) with light purple accents
- CTAs: purple-600/700 hover states
- Cards: white with `shadow-sm` borders
- Category badges: tinted with category color

---

## 📝 License

MIT — do whatever you want with it.
