# Genr8CV Demo Deployment

This project uses separate hosting for each part of the demo:

- **Frontend:** Next.js on Vercel, rooted at `frontend/`
- **Backend:** FastAPI on Railway, rooted at the repository root

## Deploy the FastAPI backend to Railway

1. Create a Railway service from the GitHub repository `SruthiKondiparthy/applify-ai`.
2. Keep the service root directory at `/`. Railway should detect the root `requirements.txt` with Railpack.
3. Set the service start command to:

   ```bash
   uvicorn main:app --host 0.0.0.0 --port $PORT
   ```

4. Add service variables:
   - `MISTRAL_API_KEY`: secret API key from Mistral.
   - `MISTRAL_MODEL=mistral-small-4-0-26-03` (optional; this is the default).
   - `CORS_ORIGINS`: the exact Vercel frontend origin, with no trailing slash. Multiple origins may be comma-separated.
   - `PYTHONUNBUFFERED=1` (optional, useful for logs).

   The backend uses Mistral Small 4 through the EU regional endpoint. It does not fall back to a different provider if Mistral is unavailable.

5. Deploy the service, then create its public domain under **Settings → Networking → Public Networking**.

## Connect the Vercel frontend

In the Vercel frontend project's Environment Variables, set:

- `NEXT_PUBLIC_API_URL` = the Railway public domain, for example `https://your-service.up.railway.app`

Apply it to the Production environment (and Preview if needed), then redeploy the frontend. The frontend reads this value at build time. If it is missing, the client falls back to `/api` on the Vercel origin.

## Verify the demo

- Open the backend `/health` endpoint and confirm it returns `{"status":"ok"}`.
- Open `/docs` to confirm FastAPI is reachable.
- In the Vercel app, paste a job description, analyze it, enter candidate details, review them, and generate documents.
- Select the PDF and Word download option and confirm both files open.

## Cost and privacy limits

- Railway resource usage is billed separately from the LLM provider. Configure a usage alert and a hard usage limit in Railway; reaching the hard limit takes workloads offline.
- This demo has no user authentication or API rate limiting. Anyone who can reach the backend can call its generation endpoints and use the configured AI provider quota.
- Candidate details and job descriptions are sent to Mistral's EU inference endpoint for generation. Mistral says EU regional inference is processed in EU/EFTA data centers; account and billing metadata may still be handled outside the region. Review Mistral's current terms and privacy requirements before using real applicant data.
- The app does not store candidate information on its server or in browser storage. Use synthetic data until the privacy requirements for your intended launch have been reviewed.

## CI/CD

`.github/workflows/backend-ci.yml` runs backend tests, linting, and Docker builds; it does not deploy the backend. Railway can deploy from the connected GitHub branch. The Vercel frontend deploy remains a separate workflow.
