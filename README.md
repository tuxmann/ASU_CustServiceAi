# Advanced Customer Service AI

A portfolio-quality full-stack application demonstrating advanced multi-agent RAG/CAG architecture with LangGraph, FastAPI, and Next.js.

## 🎯 Project Overview

This system showcases three distinct retrieval strategies through specialized AI agents:

- **🤖 Billing Agent** - Hybrid RAG/CAG (first-query retrieval, then cached)
- **🔧 Technical Agent** - Pure RAG (fresh retrieval every query)
- **📋 Policy Agent** - Pure CAG (cached on initialization)

### Key Features

- ✨ Real-time streaming chat interface with Server-Sent Events
- 🧠 LangGraph multi-agent orchestration
- 💰 Cost-optimized routing (AWS Bedrock Nova Lite)
- 🎨 Modern UI with shadcn/ui and Tailwind CSS
- 💾 Session persistence across browser refreshes
- 🔍 ChromaDB vector database with semantic search
- ♿ WCAG AA accessible interface
- 📊 Analytics and routing decision logging

## 🏗️ Architecture

### Tech Stack

**Frontend:**
- Next.js 14.2+ (App Router)
- TypeScript 5.3+
- Tailwind CSS + shadcn/ui
- React 18.3+

**Backend:**
- Python 3.11+
- FastAPI 0.110+
- LangGraph (multi-agent orchestration)
- ChromaDB 0.4.22+ (vector database)
- OpenAI API (embeddings + responses)
- AWS Bedrock (cost-effective routing)

**Monorepo:**
- npm workspaces
- Organized packages: `backend/`, `frontend/`, `shared/`

## 📁 Project Structure

```
CustServiceAi/
├── packages/
│   ├── backend/          # Python FastAPI + LangGraph agents
│   ├── frontend/         # Next.js TypeScript application
│   └── shared/           # Shared TypeScript types
├── docs/
│   ├── prd.md           # Product Requirements (514 lines)
│   ├── front-end-spec.md # UI/UX Specification (903 lines)
│   └── architecture.md   # Technical Architecture (1666 lines)
├── scripts/              # Setup and utility scripts
└── package.json          # Root workspace configuration
```

## 🚀 Quick Start

### Prerequisites

- Node.js 20+ (currently 18.19.1 - upgrade recommended)
- npm 10+ (currently 9.2.0 - upgrade recommended)
- Python 3.11+
- Git

### Installation

```bash
# Clone repository
git clone <repo-url>
cd CustServiceAi

# Install frontend dependencies
npm install

# Setup backend (coming soon - Epic 2-4 from PRD)
cd packages/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Environment Configuration

#### Frontend

```bash
cd packages/frontend
cp .env.local.example .env.local
# Edit .env.local with:
# NEXT_PUBLIC_API_URL=http://localhost:8000
```

#### Backend (coming soon)

```bash
cd packages/backend
cp .env.example .env
# Edit .env with:
# OPENAI_API_KEY=your-key
# AWS_ACCESS_KEY_ID=your-key (optional)
# AWS_SECRET_ACCESS_KEY=your-key (optional)
```

### Development

```bash
# Start frontend only (backend coming soon)
npm run dev:frontend

# Frontend will be available at http://localhost:3000
```

**Full system** (after backend implementation):
```bash
# Start both frontend and backend
npm run dev
```

## 📚 Documentation

Comprehensive documentation is available in the `docs/` directory:

- **[PRD](docs/prd.md)** - 6 Epics, 30 Stories with full acceptance criteria
- **[Frontend Spec](docs/front-end-spec.md)** - Complete UI/UX design specification
- **[Architecture](docs/architecture.md)** - Full-stack technical architecture

### Documentation Highlights

- **3,083 lines** of detailed specifications
- Complete API specification (OpenAPI 3.0)
- Sequence diagrams for core workflows
- Component architecture with interaction diagrams
- Testing strategy with code examples
- Deployment architecture and CI/CD pipeline

## ✅ Current Status

### Completed (Epic 1 - Foundation)

- ✅ Monorepo structure initialized
- ✅ Next.js 14 frontend with TypeScript
- ✅ Tailwind CSS + shadcn/ui configured
- ✅ Core UI components (Button, Input, Card, Badge, ScrollArea)
- ✅ Chat interface components
- ✅ API client with SSE streaming support
- ✅ Session management hooks
- ✅ Responsive layout with accessibility features

### In Progress

- 🔄 Backend FastAPI setup (Epic 2-4)
- 🔄 LangGraph multi-agent system
- 🔄 ChromaDB data pipeline
- 🔄 Mock document creation

### Upcoming

- ⏳ Agent implementation (Billing, Technical, Policy)
- ⏳ Session persistence backend
- ⏳ Analytics and logging
- ⏳ Testing suite (unit, integration, E2E)
- ⏳ Deployment configuration

## 🧪 Testing

```bash
# Frontend tests
npm run test:frontend

# Backend tests (coming soon)
npm run test:backend

# E2E tests (coming soon)
npm run test:e2e
```

## 📝 Development Workflow

### Epic-Based Development

Following the PRD structure:

1. **Epic 1: Foundation** ✅ Complete
2. **Epic 2: Data Pipeline** 🔄 Next
3. **Epic 3: Agent System** ⏳ Upcoming
4. **Epic 4: Backend API** ⏳ Upcoming
5. **Epic 5: Frontend Integration** ⏳ Upcoming
6. **Epic 6: Testing & Polish** ⏳ Upcoming

## 🎨 Design System

### Color Palette

- **Primary Blue** (#3B82F6) - Links, actions, Billing Agent
- **Accent Green** (#10B981) - Technical Agent
- **Secondary Purple** (#8B5CF6) - Policy Agent
- **Neutral Gray** - Text, borders, backgrounds

### Typography

- **Font:** Inter (sans-serif)
- **Sizes:** 12px (caption) → 32px (H1)
- **Line Height:** 1.3-1.5 for readability

## 🤝 Contributing

This is a portfolio project demonstrating AI engineering skills. Contributions, feedback, and suggestions are welcome!

### Development Guidelines

- Follow the architecture patterns defined in `docs/architecture.md`
- Maintain TypeScript strict mode
- Write tests for new features
- Use conventional commit messages
- Run linters before committing

## 📄 License

MIT License - feel free to use this project for learning and portfolio purposes.

## 🔗 Links

- **Portfolio:** [Coming Soon]
- **Demo Video:** [Coming Soon]
- **Blog Post:** [Coming Soon]

## 👨‍💻 Author

Built as a portfolio project to demonstrate:
- Advanced AI/ML engineering (RAG, CAG, LangGraph)
- Full-stack development (Next.js, FastAPI)
- System architecture and design
- Technical documentation
- Production-ready code quality

---

**Status:** 🚧 Active Development - Frontend Complete, Backend In Progress

**Last Updated:** October 27, 2025

