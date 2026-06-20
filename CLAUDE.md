# KetoPro — Claude Code Build Specification
# Repo: automation-agent-without-anthropic
# Agent: Gemini 1.5 Flash (Google AI Studio — FREE tier)

## Project Overview
KetoPro is a keto diet macro tracking web application.
Build it as 3 Spring Boot microservices + React frontend
+ Spring Cloud Gateway. Start with user-service and build
in sequence. Include all AI agent files at the end.

## GitHub Repository
Name: automation-agent-without-anthropic
URL:  https://github.com/mehtaniravm/automation-agent-without-anthropic

## Technology Stack
Backend:     Java 21, Spring Boot 3.3, Spring Data JPA, Spring Security
Gateway:     Spring Cloud Gateway 4.x
Database:    PostgreSQL 16 + Flyway migrations (one DB per service)
Frontend:    React 18, TypeScript, Vite, Tailwind CSS, Recharts, Axios
Containers:  Docker + docker-compose (local dev)
Deployment:  Kubernetes / GKE
AI Agents:   Python 3.11 + google-generativeai library + PyGithub (GitHub Actions)

## Services and Ports
user-service        port 8081   package com.ketopro.user
macro-service       port 8082   package com.ketopro.macro
analytics-service   port 8083   package com.ketopro.analytics
gateway             port 8080   package com.ketopro.gateway
frontend            port 3000

## Build Order (strictly in this sequence)
1.  user-service       — auth, JWT, BCrypt passwords
2.  macro-service      — food entries, calorie calculation
3.  analytics-service  — weekly reports, goals, Feign client
4.  gateway            — JWT filter, routing, CORS
5.  frontend           — React UI, all 6 pages
6.  docker-compose.yml — wires all services + 3 DBs
7.  k8s/               — Kubernetes manifests for GKE
8.  .github/workflows/ + agents/ — AI agent files (already present in repo)

## CRITICAL: Calorie Formula
ALWAYS use: protein*4 + carbs*4 + fat*9
Fat is 9 cal/gram NOT 4. This is the most common bug. Never use 4.0 for fat.

## user-service Spec
DB: users_db (port 5433 in docker-compose)
Endpoints:
  POST /auth/register  { email, password, firstName, lastName } → JWT
  POST /auth/login     { email, password } → JWT + refreshToken
  POST /auth/refresh   { refreshToken } → new JWT
  GET  /users/me       (JWT) → user profile
  PUT  /users/me       (JWT) → update profile
JWT: 15 min expiry, HS256, secret from env JWT_SECRET (min 32 chars)
Passwords: BCrypt strength 12
Response wrapper: { success, data, message, timestamp }

## macro-service Spec
DB: macros_db (port 5434 in docker-compose)
User ID comes from X-User-Id header injected by gateway — do NOT validate JWT again.
Endpoints:
  POST   /api/macros           { foodName, proteinGrams, carbGrams, fatGrams,
                                 fiberGrams, mealType, entryDate }
  GET    /api/macros           ?date=YYYY-MM-DD &mealType=BREAKFAST
  GET    /api/macros/{id}
  PUT    /api/macros/{id}
  DELETE /api/macros/{id}      (owner check)
  GET    /api/daily-summary    ?date=YYYY-MM-DD
MealType enum: BREAKFAST, LUNCH, DINNER, SNACK

## analytics-service Spec
DB: analytics_db (port 5435 in docker-compose)
Calls macro-service via OpenFeign client.
Endpoints:
  GET  /api/goals
  POST /api/goals              { dailyCalorieTarget, dailyProteinTarget,
                                 dailyCarbTarget, dailyFatTarget }
  GET  /api/reports/weekly     ?weekStart=YYYY-MM-DD

## gateway Spec
JWT validation → extracts userId → adds X-User-Id header
Public: /auth/**, /actuator/**
Protected: /api/**, /users/**
CORS: allow http://localhost:3000 in dev

## frontend Spec
6 pages: LoginPage, RegisterPage, DashboardPage, LogPage, ReportsPage, GoalsPage
Auth: JWT in memory (never localStorage).
Dashboard: PieChart today's macro split + entry list
API base: http://localhost:8080 (dev) from VITE_API_URL

## Coding Conventions
- Constructor injection only
- No business logic in controllers
- Tests: JUnit 5 + Mockito + Testcontainers
- Minimum 1 unit test class per Service class

## AI Agent Files
Agent type: GEMINI (uses google-generativeai Python library)
Model: gemini-1.5-flash
Secret name: GEMINI_API_KEY (get free at aistudio.google.com)
Files are already in the repo — DO NOT recreate:
  .github/workflows/issue-agent.yml
  .github/workflows/review-agent.yml
  agents/issue_agent.py
  agents/review_agent.py

## How to Start
Say: 'Build user-service' to begin.
After each service: run tests before moving to next.
