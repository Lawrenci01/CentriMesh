# Render Deployment

This repo includes a `render.yaml` blueprint that creates:

- Docker web service: `sentrymesh-backend`
- PostgreSQL database: `sentrymesh-db`
- Health check: `/healthz`
- Database env var: `DATABASE_URL`
- Optional demo seed env var: `SEED_DEMO_DATA=true`

## Deploy

1. Push this repository to GitHub or GitLab.
2. In Render, create a new Blueprint and select this repo.
3. When Render asks for `BACKEND_CORS_ORIGINS`, enter the frontend origin only, not the API path.

Examples:

```txt
https://your-frontend.vercel.app
```

or multiple origins:

```txt
https://your-frontend.vercel.app,http://localhost:5173
```

## Frontend API Base URL

After deploy, set the frontend API base URL to:

```txt
https://YOUR_RENDER_SERVICE.onrender.com/api/v1
```

The backend root should return a welcome message, and the Render health check should pass at:

```txt
https://YOUR_RENDER_SERVICE.onrender.com/healthz
```

## Demo Accounts

The Render blueprint sets `SEED_DEMO_DATA=true`, so deploy startup runs migrations and reseeds the documented demo rows.

```txt
Resident: user123@gmail.com / 12345678
Responder: responder123@gmail.com / 12345678
```

Turn `SEED_DEMO_DATA` off before using this as a real production database.
