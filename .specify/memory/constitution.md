<!-- SYNC IMPACT REPORT (Generated: 2026-01-21)
VERSION BUMP: 3.0.0 (Phase III: Todo AI Chatbot Constitution)

MODIFIED PRINCIPLES:
- Principle I: Expanded to include MCP governance and agentic development
- Principle II: Enhanced security with MCP tool governance and user isolation
- Principle III: Updated to include stateless conversation model
- Principle IV: Expanded to include AI agent behavior requirements
- Principle V: Updated API contracts to include chat endpoints
- Principle VI: Enhanced to include conversation and message persistence

ADDED SECTIONS:
  ✅ MCP Tool Governance
  ✅ Stateless Conversation Model
  ✅ AI Agent Integration Requirements
  ✅ Chat UI Specifications
  ✅ OpenAI Agents SDK Integration

TEMPLATES REQUIRING UPDATES:
  ✅ spec-template.md - Updated for chatbot features
  ✅ plan-template.md - Updated for AI/MCP architecture
  ✅ tasks-template.md - Updated for agent-driven tasks
  ✅ phr-template.prompt.md - Updated for Phase III work

FOLLOW-UP ITEMS: None deferred
-->

# The Evolution of Todo - Phase III Constitution

## Executive Summary

The Evolution of Todo advances from Phase II (secure, multi-user web application with JWT authentication and Neon PostgreSQL) to Phase III: an AI-powered chatbot integrated into the existing full-stack system. This constitution establishes immutable governance principles for Phase III development, ensuring all agents, developers, and systems operate under unified goals: natural language task management, MCP tool governance, stateless backend design, secure user isolation, and agentic development.

**Target Audience**: Hackathon judges, developers, and Claude Code agents implementing via Spec-Kit Plus.

**Horizon**: Phase III introduces an AI chatbot that allows authenticated users to manage their tasks using natural language, with all operations occurring through MCP tools while maintaining complete statelessness.

---

## Core Principles

### Principle I: Spec-First Agentic Development (MANDATORY)

Every feature, bug fix, and architectural decision begins with written specification—never with code. Specifications MUST be reviewed and approved before implementation begins. All development happens via Claude Code agents following the Spec-Kit Plus workflow.

**Non-negotiable rules:**
- No code changes without a corresponding spec in `specs/<feature>/spec.md`
- Specs define acceptance criteria, API contracts, data models, and error handling
- All stakeholders (user, agents, reviewers) approve the spec before agents touch code
- Specification changes trigger plan updates; plan changes trigger task regeneration
- All development MUST be agent-driven; manual coding is strictly prohibited
- MCP tools must be defined in specs before AI agent implementation

**Rationale**: Spec-first ensures alignment, prevents wasted effort, enables parallel agent work, maintains clear audit trail for hackathon evaluation, and ensures all AI behavior is governed by clear specifications.

---

### Principle II: MCP Tool Governance & Security (NON-NEGOTIABLE)

Every task operation MUST occur via MCP tools. No direct database access by AI agents. All operations enforce authenticated user isolation.

**Non-negotiable rules:**
- All task operations MUST occur via MCP tools (no direct database access by AI agent)
- MCP tools must be stateless, schema-defined, and enforce authenticated user_id
- All authenticated endpoints MUST extract `user_id` from the JWT token (never from request body or query params)
- All database queries MUST filter by `user_id` in WHERE clauses; violations are security failures
- All tests MUST verify that accessing another user's task returns 403 Forbidden
- Secrets (BETTER_AUTH_SECRET, database credentials) are NEVER hardcoded; use `.env` and runtime injection
- API responses MUST NOT leak user information across tenant boundaries

**Rationale**: MCP governance ensures all AI operations are controlled, auditable, and secure; multi-user SaaS demands uncompromising isolation.

---

### Principle III: Stateless Conversation Model (MANDATORY)

The backend maintains no in-memory server state. Every chat request loads conversation history from database, executes AI agent, persists new messages, and returns the final response. The system must survive server restarts without data loss.

**Non-negotiable workflow:**
1. User sends chat message via Chat UI
2. Chat API validates JWT and extracts user_id
3. Backend loads conversation history from database for that user
4. AI Agent processes message and selects appropriate MCP tools
5. MCP tools execute database operations with user_id scoping
6. New messages are persisted to database
7. Final response is returned to user
8. No server-side in-memory state is maintained

**Benefits:**
- Scalability: Multiple backend instances can handle requests without coordination
- Reliability: Server restarts don't lose conversation state
- Auditability: All conversation history is persisted and retrievable
- Predictability: Same inputs always produce same outputs

**Rationale**: Stateless design enables horizontal scaling, eliminates coordination overhead, and ensures system resilience.

---

### Principle IV: AI Agent Behavior & MCP Integration (MANDATORY)

AI agents use OpenAI Agents SDK to interpret natural language, select and chain MCP tools, handle ambiguous input and errors, and generate user-friendly responses. All AI behavior must be predictable and explainable.

**Non-negotiable rules:**
- AI agents MUST interpret user intent from natural language
- AI agents MUST select and chain appropriate MCP tools based on user requests
- AI agents MUST handle ambiguous input gracefully and ask for clarification
- AI agents MUST generate clear, user-friendly responses
- AI agents MUST NOT bypass MCP tools for any database operations
- All AI tool usage MUST be logged for debugging and audit purposes
- Error handling MUST provide meaningful feedback to users

**Rationale**: Clear AI behavior ensures predictable, explainable interactions that judges can understand without reading code.

---

### Principle V: RESTful API with Chat Endpoints (MANDATORY)

All backend operations expose RESTful endpoints with strict request/response schemas, error taxonomy, and status codes. Chat endpoints follow the same security and isolation principles as other endpoints.

**Core endpoints (user isolation enforced):**

| Method | Endpoint | Description | Auth | Response |
|--------|----------|-------------|------|----------|
| GET | `/api/users/{user_id}/tasks` | List all tasks | Yes | `[{id, title, description, completed, created_at}]` |
| POST | `/api/users/{user_id}/tasks` | Create task | Yes | `{id, title, description, completed, created_at}` |
| GET | `/api/users/{user_id}/tasks/{id}` | Get task details | Yes | `{id, title, description, completed, created_at}` |
| PUT | `/api/users/{user_id}/tasks/{id}` | Update task | Yes | `{id, title, description, completed, created_at}` |
| DELETE | `/api/users/{user_id}/tasks/{id}` | Delete task | Yes | `{success: true}` |
| PATCH | `/api/users/{user_id}/tasks/{id}/complete` | Toggle completion | Yes | `{id, completed}` |
| POST | `/api/users/{user_id}/chat` | Chat with AI agent | Yes | `{response: string, conversation_id: string}` |

**Chat-specific endpoints:**
| Method | Endpoint | Description | Auth | Response |
|--------|----------|-------------|------|----------|
| GET | `/api/users/{user_id}/conversations` | List user conversations | Yes | `[{id, title, created_at, updated_at}]` |
| GET | `/api/users/{user_id}/conversations/{id}` | Get conversation history | Yes | `[{id, role, content, created_at}]` |

**Error taxonomy:**
- `400 Bad Request`: Invalid request body, missing required fields
- `401 Unauthorized`: Missing or invalid JWT token
- `403 Forbidden`: Authenticated user accessing another user's resource
- `404 Not Found`: Task/conversation does not exist (or belongs to another user)
- `409 Conflict`: Business logic violation (e.g., duplicate task name)
- `500 Internal Server Error`: Server-side failure (log details; return generic message to client)

**Rationale**: Explicit contracts enable frontend-backend decoupling, simplify debugging, and provide clear boundaries for agent code generation.

---

### Principle VI: Persistent Storage with Conversation Continuity (MANDATORY)

All data persists in Neon Serverless PostgreSQL. No in-memory state is preserved across restarts. Conversation history and messages are stored separately to maintain continuity.

**Non-negotiable rules:**
- Database schema is versioned; migrations are tracked in version control
- Every table includes `created_at` and `updated_at` timestamps (UTC)
- No raw SQL; all queries use SQLModel ORM
- Backup/restore procedures documented and tested
- Development environment uses a separate Neon branch or local PostgreSQL for safety
- Conversations and messages tables must preserve chat history across server restarts

**Schema overview:**

```sql
-- Users table (managed by Better Auth, read-only for backend)
table users {
  id: string (primary key)
  email: string (unique)
  name: string (optional)
  created_at: timestamp
}

-- Tasks table (existing from Phase II)
table tasks {
  id: uuid (primary key)
  user_id: string (foreign key → users.id) -- MANDATORY: enforces multi-user isolation
  title: string (required)
  description: string (optional)
  completed: boolean (default: false)
  created_at: timestamp (UTC)
  updated_at: timestamp (UTC)

  -- Index on (user_id, created_at) for efficient queries
}

-- Conversations table (new for Phase III)
table conversations {
  id: uuid (primary key)
  user_id: string (foreign key → users.id) -- MANDATORY: enforces multi-user isolation
  title: string (optional, generated from first message)
  created_at: timestamp (UTC)
  updated_at: timestamp (UTC)
}

-- Messages table (new for Phase III)
table messages {
  id: uuid (primary key)
  conversation_id: uuid (foreign key → conversations.id)
  role: string (enum: 'user', 'assistant', 'system')
  content: text (required)
  created_at: timestamp (UTC)
}
```

**Rationale**: Neon eliminates operational burden (serverless), provides ACID guarantees, enables conversation continuity, and scales automatically for hackathon load.

---

## Technology Stack & Tools

| Layer | Technology/Tool | Version | Purpose |
|-------|-----------------|---------|---------|
| **Frontend** | Next.js (App Router) | 16+ | React framework with built-in server components |
| **Frontend** | TypeScript | 5+ | Type-safe JavaScript |
| **Frontend** | Tailwind CSS | 4+ | Utility-first CSS |
| **Frontend** | Better Auth | Latest | Multi-method auth (email/password, social) |
| **Frontend** | React Query / SWR | Latest | Server state management |
| **Frontend** | ChatKit-like UI | Custom | Professional chat interface |
| **Backend** | Python FastAPI | 0.100+ | Async web framework with auto OpenAPI |
| **Backend** | SQLModel | 0.0.14+ | SQLAlchemy + Pydantic ORM |
| **Backend** | Pydantic | 2+ | Data validation |
| **Backend** | python-dotenv | Latest | Environment variable management |
| **AI Layer** | OpenAI Agents SDK | Latest | AI agent orchestration |
| **AI Layer** | MCP Server | Latest | Tool execution layer |
| **Database** | Neon PostgreSQL | Latest | Serverless PostgreSQL |
| **Database** | Alembic | Latest | Database migration tool |
| **Containerization** | Docker | Latest | Container runtime |
| **Containerization** | Docker Compose | Latest | Multi-container orchestration |
| **Spec-Driven Dev** | Spec-Kit Plus | Latest | Specification templates, scripts, CI hooks |
| **Agent Development** | Claude Code | Latest | Autonomous agent for implementation |

---

## Development Workflow

### High-Level Flow (Mandatory)

```
Constitution (this file)
         ↓
Feature Specification (specs/<feature>/spec.md)
         ↓
Architecture Plan (specs/<feature>/plan.md)
         ↓
Actionable Tasks (specs/<feature>/tasks.md)
         ↓
Agent Implementation (frontend + backend + AI + database)
         ↓
Integration Testing (full-stack via docker-compose)
         ↓
Demo Readiness (sample users, tasks, UI walkthrough)
```

### Execution Rules (Agent-Centric)

1. **No Manual Coding**: All development happens via Claude Code agents and skills. Humans write specs; agents implement.
2. **Branching**: Create feature branches per spec (`git checkout -b spec/<feature-name>`). Merge to main only after full integration test passes.
3. **Commit Message Format**: Scope + description + co-author:
   ```
   feat(chat): implement chat endpoint with conversation persistence

   - Added POST /api/users/{user_id}/chat endpoint
   - Loads conversation history from database
   - Executes AI agent with MCP tools
   - Persists user and assistant messages
   - Returns final response to frontend

   Co-Authored-By: Claude Haiku 4.5 <noreply@anthropic.com>
   ```
4. **Testing Gate**: No code merges without:
   - Unit tests passing (backend: pytest, frontend: vitest)
   - Integration tests passing (end-to-end via docker-compose)
   - Security audit (JWT validation, user isolation verified)
   - MCP tool execution verified
5. **Spec Updates**: If implementation discovers spec gaps, update spec first, then update plan and tasks.

---

## Monorepo Structure

```
phase-3-chatbot/
├── .specify/                   # Spec-Kit Plus templates and scripts
│   ├── memory/
│   │   └── constitution.md     # This file (authoritative governance)
│   ├── templates/
│   │   ├── spec-template.md
│   │   ├── plan-template.md
│   │   ├── tasks-template.md
│   │   ├── phr-template.prompt.md
│   │   ├── agent-file-template.md
│   │   └── commands/           # Skill definitions
│   └── scripts/
│       ├── bash/
│       │   └── create-phr.sh
│       └── hooks/              # Pre-commit, pre-push hooks
├── specs/                      # Feature specifications
│   ├── agents/                 # Agent specifications
│   │   ├── chat-architecture-planner.md
│   │   ├── mcp-tool-designer.md
│   │   ├── ai-agent-engineer.md
│   │   ├── chat-backend-engineer.md
│   │   ├── chat-frontend-engineer.md
│   │   └── integration-tester-ai.md
│   ├── tasks-core/
│   │   ├── spec.md            # Feature specification
│   │   ├── plan.md            # Architecture plan
│   │   └── tasks.md           # Actionable tasks
│   └── chatbot-integration/
│       ├── spec.md
│       ├── plan.md
│       └── tasks.md
├── frontend/                   # Next.js app
│   ├── src/
│   │   ├── app/               # App Router pages
│   │   ├── components/        # React components
│   │   │   └── chat/          # Chat-specific components
│   │   ├── lib/               # Utilities (auth, API client)
│   │   └── styles/            # Global styles
│   ├── package.json
│   ├── tsconfig.json
│   ├── next.config.js
│   └── CLAUDE.md              # Frontend-specific guidance
├── backend/                    # FastAPI app
│   ├── app/
│   │   ├── main.py            # FastAPI app initialization
│   │   ├── middleware/        # Auth, CORS, etc.
│   │   ├── routes/            # Endpoint handlers
│   │   │   └── chat.py        # Chat endpoint handlers
│   │   ├── models/            # SQLModel ORM models
│   │   ├── schemas/           # Pydantic request/response schemas
│   │   ├── services/          # Business logic
│   │   └── core/              # Config, dependencies
│   ├── agents/                # AI agent configurations
│   ├── tools/                 # MCP tool implementations
│   ├── migrations/            # Alembic database migrations
│   ├── tests/                 # Pytest test suite
│   ├── requirements.txt
│   ├── Dockerfile
│   └── CLAUDE.md              # Backend-specific guidance
├── mcp-server/                # MCP server for tool execution
│   ├── tools/                 # MCP tool definitions
│   ├── server.py              # MCP server implementation
│   └── config.py              # MCP configuration
├── docker-compose.yml         # Multi-container orchestration
├── .gitignore
├── .env.example               # Template for environment variables
├── CLAUDE.md                  # Root guidance (this project's rules)
├── history/                   # Prompt History Records and ADRs
│   ├── prompts/
│   │   ├── constitution/      # PHRs for constitution changes
│   │   ├── <feature-name>/    # Feature-specific PHRs
│   │   └── general/           # General/cross-cutting PHRs
│   └── adr/                   # Architecture Decision Records
└── README.md                  # User-facing project intro
```

---

## Non-Functional Requirements

### Code Quality
- **TypeScript**: Strict mode, no `any`, ESLint rules enforced in CI
- **Python**: PEP 8, type hints, mypy passes
- **Test Coverage**: ≥80% for auth/security/MCP code; ≥70% overall
- **Documentation**: Every public function has a docstring; complex logic has inline comments explaining "why"

### Performance
- **API latency**: p95 <200ms for task operations (local dev)
- **Chat response time**: p95 <3s for AI agent processing
- **Database**: Queries use indexes; n+1 queries forbidden
- **Frontend**: Lighthouse score ≥90 (performance, accessibility, best practices)

### Security
- **Authentication**: JWT expiry enforced; token never expires >24h
- **Authorization**: All endpoints verify user_id from token; 403 Forbidden on cross-user access
- **MCP Tools**: All operations must enforce user_id scoping
- **Secrets**: NEVER hardcoded; loaded from `.env` at runtime
- **HTTPS**: All production endpoints require HTTPS; certificates managed by hosting provider
- **CORS**: Configured explicitly; no wildcard `*` in production

### Observability
- **Logging**: Structured JSON logs (FastAPI); correlate requests by `request_id`
- **Error Handling**: All exceptions caught; user-friendly error messages returned; full stack trace logged server-side
- **Monitoring**: Task count, API latency, auth success/failure rates tracked
- **AI Agent Logs**: Tool usage and conversation flow logged for debugging

### Accessibility
- **Frontend**: WCAG 2.1 AA compliance (keyboard navigation, screen reader support, color contrast)
- **Color**: Never use color alone to convey information
- **Chat Interface**: Accessible for users with disabilities

---

## Constraints & Non-Goals

### In Scope (Phase III)
- ✅ Natural language task management via chatbot
- ✅ MCP tool governance for all task operations
- ✅ Stateless conversation model with database persistence
- ✅ Integration with existing Phase II authentication
- ✅ Professional chat UI with smooth UX
- ✅ OpenAI Agents SDK integration
- ✅ Complete system integration testing

### Out of Scope (Phase III)
- ❌ Voice input/output capabilities — *reserved for future phases*
- ❌ File attachments in chat — *reserved for future phases*
- ❌ Advanced AI features like task suggestions — *reserved for future phases*
- ❌ Real-time collaborative editing — *future phases*
- ❌ Email notifications for tasks — *future phases*

### Hard Constraints (Violations Prohibited)
- ❌ No manual coding — all work must be agent-driven
- ❌ No in-memory server state — complete statelessness required
- ❌ No frontend business logic — all logic in backend/MCP tools
- ❌ No agent bypassing MCP tools — all operations via MCP only

---

## Agent Roles (Authoritative)

### Phase III Agent Responsibilities:
- **chat-architecture-planner**: System design authority for chatbot architecture
- **mcp-tool-designer**: MCP tool specifications and implementations
- **ai-agent-engineer**: AI behavior and tool usage logic
- **chat-backend-engineer**: API orchestration and database persistence
- **chat-frontend-engineer**: Chat UI and user experience
- **integration-tester-ai**: Validation and testing of complete system

**Constraint**: Agents may NOT exceed their defined scope as specified in their respective .md files.

---

## Governance & Amendment

### Authority
This constitution is the **authoritative source of truth** for Phase III governance. All specifications, plans, tasks, and implementations MUST comply with these principles.

### Amendment Process
1. Propose amendment as a GitHub issue or in team discussion
2. Document rationale (why existing principle insufficient)
3. Draft updated principle or new section
4. Obtain consensus from core team
5. Update constitution.md with new version (bump CONSTITUTION_VERSION)
6. Create an ADR (Architecture Decision Record) documenting the decision
7. Merge to main branch
8. Notify all agents (via .specify updates) of the change

### Version Bumping
- **MAJOR**: Backward-incompatible principle removal or redefinition (e.g., switching from stateless to stateful model)
- **MINOR**: New principle added, or existing principle significantly expanded
- **PATCH**: Clarifications, wording improvements, typo fixes

### Compliance Review
- **Before Implementation**: Every spec is checked against core principles (esp. Principles II & III)
- **During Code Review**: Reviewers verify user isolation (Principle II), MCP governance (Principle II), stateless design (Principle III)
- **After Testing**: Integration tests validate multi-user isolation, MCP tool usage, and conversation persistence

### Governance Cycle
- Review constitution quarterly or when new phases begin
- Minor amendments can happen ad-hoc with team approval
- Major amendments require 2+ week notice and full team sign-off

---

## Guidance & Support

### Development Guidance
- **Root**: `CLAUDE.md` in repository root — general project guidelines
- **Frontend**: `frontend/CLAUDE.md` — React, Next.js, Better Auth, ChatKit specifics
- **Backend**: `backend/CLAUDE.md` — FastAPI, SQLModel, database, AI integration specifics
- **MCP**: `mcp-server/CLAUDE.md` — MCP tool development and integration specifics
- **Templates**: `.specify/templates/` — spec, plan, tasks, PHR, ADR templates

### Running Locally
```bash
# Prerequisites: Docker, Docker Compose, Node 18+, Python 3.11+, OpenAI API key

# Clone and setup
git clone <repo>
cd phase-3-chatbot
cp .env.example .env          # Configure Neon credentials and API keys
docker-compose up             # Bring up frontend, backend, database, MCP server

# Frontend available at http://localhost:3000
# Backend API at http://localhost:8000
# Swagger docs at http://localhost:8000/docs
# MCP server at http://localhost:8001
```

### Getting Help
- Repository issues: https://github.com/anthropics/claude-code/issues
- Spec-Kit Plus docs: Embedded in `.specify/` templates
- Claude Code guidance: Run `/help` in Claude Code CLI

---

## Success Criteria (Phase III Complete)

- ✅ Users can manage todos via natural language chat
- ✅ All operations use MCP tools exclusively
- ✅ Conversations persist across server restarts
- ✅ System maintains complete statelessness
- ✅ Full user isolation maintained throughout
- ✅ Professional, responsive chat UI
- ✅ Hackathon judges can understand system without reading code
- ✅ Complete integration testing passed
- ✅ All development completed via agent-driven workflow

---

**Version**: 3.0.0 | **Ratified**: 2026-01-21 | **Last Amended**: 2026-01-21 | **Author**: Claude Haiku 4.5 (Spec-Driven Development)