# Secret Manager frontend

React and Vite serve the UI separately from Django. Use Node 24 and the existing Django virtual environment. Start the configured PostgreSQL database first.

From the repository root in PowerShell, start Django.

```powershell
.\venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

In a second terminal from the repository root, start the UI.

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev
```

Open the URL printed by Vite. Set the DJANGO_URL environment variable before starting Vite to override the default http://127.0.0.1:8000 upstream. The proxy forwards /api/v1/ to Django. For production, serve the contents of dist over HTTPS with a same-origin reverse proxy for /api/v1/. Keep server credentials out of the frontend.

## Account behavior

- Sign in with a Django staff account for administration or register a personal account. Django enforces access. The login endpoint only returns a token, so the UI requests a filtered admin-only audit list to distinguish staff from users. An HTTP 403 there is expected for normal users.
- Tokens live in page memory. Reloading clears the browser session. Explicit sign-out calls Django logout, which revokes the account token.
- My secrets shows the current account's own secrets. Edits use PATCH. Leave the replacement value blank to keep the current value and version. Expiration times use the browser's local time and the backend's Asia/Kolkata response format.
- Application credentials appear once. Under **Permissions → Grant access**, staff select an application and a secret by ID, name and owner username. The dropdown never receives secret values. External clients retrieve permitted values through Django with X-Client-ID and X-Client-Secret.
- Audit filters and recent statistics use up to 100 events returned by Django.

## Verification

Run `npm.cmd test` to build and run the Playwright workflow with installed Chrome. The test routes requests from the built UI to the Django test client with an in-memory SQLite database. It uses the existing Django settings and requires the project's environment variables. Set TEST_PYTHON to an absolute Python executable path if using a different virtual environment. Set BROWSER_CHANNEL to msedge to use Edge.

The test covers registration, separate dashboards, version retrieval, application registration, granting and revoking retrieval, credential rotation, deactivation, audit logs and mobile navigation. The 403 responses for a personal account checking staff access and an application after revocation are expected.
