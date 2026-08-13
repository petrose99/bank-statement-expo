# Klaar — Bank statements, sorted.

South African bank statement converter. Upload a PDF, get clean accounting-ready data (Excel, CSV, Sage, Xero, QuickBooks).

## Structure

```
apps/web/          Next.js frontend (App Router, Tailwind)
services/parser/   Python FastAPI — PDF extraction + per-bank parsers + exporters
packages/shared/   Shared TypeScript types
infra/             Docker Compose (Postgres + parser)
```

## Local development

```bash
# Start Postgres + parser service
cd infra && docker-compose up -d

# Start Next.js dev server
cd apps/web && npm run dev
```

Parser API: http://localhost:8000/health  
Web app: http://localhost:3000

## Supported banks

FNB, Standard Bank, ABSA, Nedbank, Capitec, Investec, Discovery Bank, TymeBank, African Bank + generic fallback.
