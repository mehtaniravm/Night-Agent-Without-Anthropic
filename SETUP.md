# Local Setup & Agent Testing Guide
## automation-agent-without-anthropic

---

## Prerequisites

| Tool | Version | Install |
|------|---------|---------|
| Java JDK | 21+ | https://adoptium.net |
| Maven | 3.9+ | https://maven.apache.org |
| Node.js | 18+ | https://nodejs.org |
| Docker Desktop | Latest | https://docker.com |
| Claude Code | Latest | npm install -g @anthropic-ai/claude-code |
| Git | 2.40+ | https://git-scm.com |

---

## Step 1 — Get Your API Keys

### Gemini API Key (FREE)
1. Go to https://aistudio.google.com
2. Sign in with Google account (no credit card needed)
3. Click 'Get API Key' → 'Create API Key'
4. Copy the key (starts with `AIza...`)
4. **Keep it secret — never commit to git**

### GitHub Personal Access Token
1. GitHub → Settings → Developer Settings
2. Personal Access Tokens → Fine-grained tokens → Generate new token
3. Repository: `automation-agent-without-anthropic`
4. Permissions: Issues (read/write), Contents (read/write), Pull Requests (read/write)
5. Copy the token

---

## Step 2 — Add Secrets to GitHub

1. Go to: github.com/mehtaniravm/automation-agent-without-anthropic
2. Settings → Secrets and variables → Actions
3. Add these secrets:

| Name | Value |
|------|-------|
| `GEMINI_API_KEY` | Your Gemini key from aistudio.google.com |
| `GH_TOKEN` | Your GitHub PAT |

---

## Step 3 — Build the Application with Claude Code

```bash
# Navigate to the repo
cd automation-agent-without-anthropic

# Start Claude Code
claude

# Inside the Claude Code prompt (>), type in order:
> Build user-service
# Wait for completion and tests to pass

> Build macro-service
# Wait for completion and tests to pass

> Build analytics-service
# Wait for completion and tests to pass

> Build the gateway
# Wait for completion

> Build the React frontend
# Wait for completion

> Create docker-compose.yml
# Wait for completion

> Create Kubernetes manifests in k8s/
# Wait for completion

> Show me what files were created
# Verify directory structure
```

---

## Step 4 — Run Locally

```bash
# Start all services + databases
docker-compose up --build

# Expected output (wait ~90 seconds):
# user-service    | Started UserApplication in 3.2s
# macro-service   | Started MacroApplication in 2.8s
# analytics-service | Started AnalyticsApplication in 3.1s
# gateway         | Started GatewayApplication in 2.4s
# frontend        | Local: http://localhost:3000
```

Open http://localhost:3000 in your browser.

---

## Step 5 — Test the APIs

```bash
# Register a user
curl -X POST http://localhost:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"test@example.com","password":"Test1234!","firstName":"Nirav"}'

# Save the token from the response
export TOKEN="eyJ..."

# Log a food entry
curl -X POST http://localhost:8080/api/macros \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"foodName":"Avocado","proteinGrams":2,"carbGrams":9,"fatGrams":21,"fiberGrams":7,"mealType":"LUNCH","entryDate":"2025-06-19"}'

# Verify calorie calculation (2*4 + 9*4 + 21*9 = 8+36+189 = 233)
curl "http://localhost:8080/api/daily-summary?date=2025-06-19" \
  -H "Authorization: Bearer $TOKEN"
# Expected: totalCalories: 233.0

# Set a goal
curl -X POST http://localhost:8080/api/goals \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"dailyCalorieTarget":2000,"dailyProteinTarget":150,"dailyCarbTarget":50,"dailyFatTarget":150}'
```

---

## Step 6 — Run Tests

```bash
# Test each service
cd user-service      && mvn test && cd ..
cd macro-service     && mvn test && cd ..
cd analytics-service && mvn test && cd ..

# Test with coverage (macro-service)
cd macro-service && mvn test jacoco:report
open target/site/jacoco/index.html
```

---

## Step 7 — Test the AI Agent

### Create a Test Issue

1. Go to: github.com/mehtaniravm/automation-agent-without-anthropic/issues
2. Click **New Issue**
3. Fill in:
   - **Title:** `Fat calorie calculation wrong in macro-service`
   - **Body:**
     ```
     When logging food with only fat, calories are wrong.
     Example: 20g fat shows 80 calories, should be 180 (20 * 9 = 180).
     Fat is 9 cal/gram, not 4.
     ```
4. Submit the issue
5. Add label **`ai-fix`** to the issue

### Watch the Agent Work

1. Go to **Actions** tab
2. You should see **Gemini Issue Fix Agent** running
3. Click on the run to see live logs
4. After ~60 seconds: PR is opened automatically

### Check the Results

1. Go to **Pull Requests** tab
2. Open the new PR created by the agent
3. Check **Files Changed** — agent should have fixed the multiplier (4.0 → 9.0)
4. Go back to **Actions** — **Gemini PR Review Agent** should be running
5. After ~40 seconds: Review comment appears on the PR

### Merge the Fix

1. Read the AI review summary (10-30 seconds)
2. Verify tests are passing (green checkmark)
3. Click **Merge Pull Request**
4. Confirm merge

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Agent workflow not triggering | Check label is exactly `ai-fix` (lowercase). Check Actions tab for permission errors. |
| `403 Permission denied` on git push | Verify GH_TOKEN has `contents: write`. Ensure checkout step uses `token: ${{ secrets.GH_TOKEN }}` |
| Claude returns non-JSON | The JSON parsing handles markdown fences. Check workflow logs for full error. |
| Tests fail in GitHub Actions | Run tests locally first: `cd macro-service && mvn test`. Check if Testcontainers requires Docker. |
| `docker-compose up` fails | Ensure Docker Desktop is running. Run `docker system prune` if disk full. |
| Port already in use | Check `lsof -i :8080` and kill existing processes. |
