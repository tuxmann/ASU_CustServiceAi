# Deployment Architecture


## Deployment Strategy

**Frontend Deployment:**
- **Platform:** Vercel (recommended) or Netlify
- **Build Command:** `npm run build` (Next.js production build)
- **Output Directory:** `.next` (handled automatically by Vercel)
- **CDN/Edge:** Vercel Edge Network (global, automatic)
- **Environment Variables:** Set in Vercel dashboard (NEXT_PUBLIC_API_URL)

**Backend Deployment:**
- **Platform:** AWS Lambda + API Gateway (serverless) OR AWS EC2 (traditional server)
- **Build Command:** `pip install -r requirements.txt` (dependencies only, no build step)
- **Deployment Method:** 
  - Lambda: Package as zip with dependencies, deploy via AWS CLI or SAM
  - EC2: Docker container or direct Python deployment with systemd
- **ChromaDB:** Mount EFS (Elastic File System) for persistent storage OR migrate to hosted vector DB (Pinecone, Weaviate)
- **Sessions:** Migrate to S3 for serverless OR Redis for managed state


## CI/CD Pipeline

```yaml
# .github/workflows/ci.yml
name: CI/CD Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - name: Install dependencies
        working-directory: ./packages/backend
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
          pip install pytest pytest-asyncio pytest-cov
      - name: Run tests
        working-directory: ./packages/backend
        run: pytest tests/ --cov --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v3

  frontend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
      - name: Install dependencies
        run: npm ci
      - name: Run tests
        working-directory: ./packages/frontend
        run: npm run test --coverage
      - name: Lint
        run: npm run lint

  e2e-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
      - uses: actions/setup-python@v5
      - name: Install dependencies
        run: |
          npm ci
          cd packages/backend && pip install -r requirements.txt
      - name: Start services
        run: npm run dev &
      - name: Run E2E tests
        run: npx playwright test
```


## Environments

| Environment | Frontend URL | Backend URL | Purpose |
|-------------|-------------|-------------|---------|
| Development | http://localhost:3000 | http://localhost:8000 | Local development and testing |
| Staging | https://staging.example.com | https://api-staging.example.com | Pre-production testing and demos |
| Production | https://app.example.com | https://api.example.com | Live environment (optional for portfolio) |



