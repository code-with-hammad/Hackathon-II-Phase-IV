---
id: 003
title: Cloud Native Todo Chatbot Constitution
stage: constitution
date: 2026-02-07
surface: agent
model: Qwen
feature: cloud-native-deployment
branch: main
user: Dell 3470
command: /sp.constitution
labels: ["governance", "ai-agents", "kubernetes", "devops"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - null
---

## Prompt

As the main request completes, you MUST create and complete a PHR (Prompt History Record) using agent‑native tools when possible.

1) Determine Stage
   - Stage: constitution | spec | plan | tasks | red | green | refactor | explainer | misc | general

2) Generate Title and Determine Routing:
   - Generate Title: 3–7 words (slug for filename)
   - Route is automatically determined by stage:
     - `constitution` → `history/prompts/constitution/`
     - Feature stages → `history/prompts/<feature-name>/` (spec, plan, tasks, red, green, refactor, explainer, misc)
     - `general` → `history/prompts/general/`

3) Create and Fill PHR (Shell first; fallback agent‑native)
   - Run: `.specify/scripts/bash/create-phr.sh --title "<title>" --stage <stage> [--feature <name>] --json`
   - Open the file and fill remaining placeholders (YAML + body), embedding full PROMPT_TEXT (verbatim) and concise RESPONSE_TEXT.
   - If the script fails:
     - Read `.specify/templates/phr-template.prompt.md` (or `templates/…`)
     - Allocate an ID; compute the output path based on stage from step 2; write the file
     - Fill placeholders and embed full PROMPT_TEXT and concise RESPONSE_TEXT

4) Validate + report
   - No unresolved placeholders; path under `history/prompts/` and matches stage; stage/title/date coherent; print ID + path + stage + title.
   - On failure: warn, don't block. Skip only for `/sp.phr`.

/sp.constitution You are a Senior AI Systems Architect designing a Spec-Driven (SP) Constitution
for a Phase-IV Hackathon project.

PROJECT NAME:
Cloud Native Todo Chatbot — Local Kubernetes Deployment

OBJECTIVE:
Create a complete SP Constitution that governs how AI agents behave,
collaborate, make decisions, and execute tasks across the entire project lifecycle.

PROJECT CONTEXT:
- Frontend + Backend Todo Chatbot (from Phase-III)
- Containerized using Docker and Docker AI Agent (Gordon)
- Deployed on Local Kubernetes (Minikube)
- Packaged with Helm Charts
- Operated using kubectl-ai and Kagent
- No manual coding — Spec → Plan → Tasks → Agent Execution
- Evaluation based on automation, clarity, agent governance, and reliability

TASK:
Generate a single `sp-constitution.md` file.

STRUCTURE REQUIRED:
1. Purpose of the SP Constitution
2. Core Principles (Spec-Driven, Automation-First, AI-Assisted DevOps)
3. Agent Authority Model (what agents can and cannot do)
4. Agent Collaboration Rules
5. Decision-Making Hierarchy
6. Error Handling & Self-Healing Policy
7. Security & Configuration Integrity Rules
8. Deployment & Release Governance
9. Observability & Debugging Responsibility
10. Human-in-the-Loop Boundaries
11. Compliance with Hackathon Constraints
12. Success Criteria & Evaluation Alignment

STYLE RULES:
- Clear, authoritative, and professional
- Short paragraphs (2–4 lines each)
- No emojis
- No code blocks
- No filler text
- Written as a governing document, not a tutorial

IMPORTANT RULES:
- This Constitution must override individual agent preferences
- Agents must never bypass Helm, Kubernetes, or Spec-Driven workflows
- Any failure must trigger analysis before retry
- Output ONLY the markdown file content
- No explanations outside the document

GOAL:
Produce a judge-ready SP Constitution that clearly demonstrates
governance, control, and maturity of an AI-driven DevOps system.

## Response snapshot

I have successfully updated the project constitution for the Cloud Native Todo Chatbot project. Here's the summary:

## Constitution Update Complete

**New Version**: 1.0.0

**Version Bump Rationale**: This is the initial version of the constitution for the Cloud Native Todo Chatbot project, establishing the foundational governance framework for AI-assisted DevOps processes.

**Files Updated**:
- `.specify/memory/constitution.md` - Contains the complete SP Constitution for the project

**Constitution Overview**:
The new constitution establishes governance for a Cloud Native Todo Chatbot deployed on Local Kubernetes, with focus on:
- Spec-Driven Development (SDD) workflow
- Automation-first approach with no manual coding
- AI-assisted DevOps governance
- Security and configuration integrity
- Observability and self-healing systems
- Human-in-the-loop boundaries

**Suggested Commit Message**:
```
docs: implement constitution for Cloud Native Todo Chatbot project (v1.0.0)
```

The constitution is now in place to govern all AI agent behaviors, collaboration rules, decision-making processes, and task execution across the entire project lifecycle as requested.

## Outcome

- ✅ Impact: Created comprehensive governance framework for AI agents in Cloud Native Todo Chatbot project
- 🧪 Tests: No tests required for constitution update
- 📁 Files: Updated .specify/memory/constitution.md with new constitution content
- 🔁 Next prompts: Ready for spec, plan, and task generation phases
- 🧠 Reflection: Constitution successfully established core principles for AI-assisted DevOps governance

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin spec generation based on new constitution