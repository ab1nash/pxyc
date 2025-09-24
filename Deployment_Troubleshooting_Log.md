# Deployment Troubleshooting Log (September 2025)

This document details the troubleshooting and resolution steps taken to deploy the Pxyc application to Google Cloud Platform.

## 1. Initial Problem: Backend Deployment Failing

The initial problem was that the backend deployment was failing in the GitHub Actions workflow with no logs available in Google Cloud Run. Local backend runs were successful.

### Debugging Steps:

1.  **Local Docker Build:** We attempted to build the backend Docker container locally to replicate the CI environment. This initially failed due to Docker permissions, which were resolved by running the commands with `sudo`.
2.  **Alembic Configuration Error:** When running the container locally, we discovered an `InterpolationSyntaxError` from `configparser`. This was traced to the `backend/alembic.ini` file, where `%` characters were not properly escaped.
    *   **Fix:** Escaped all `%` characters in `alembic.ini` by doubling them to `%%`.

## 2. Database Seeding on Startup

To ensure the database was not empty on a fresh deployment, we implemented a seeding mechanism.

1.  **Created `backend/init_db.py`:** A script to check if the database contains any users and, if not, to populate it with a default admin user and essential medical codes.
2.  **Updated `backend/Dockerfile`:** Modified the `CMD` instruction to run `python init_db.py` after the database migration and before starting the application server.
3.  **Secured Admin Password:** The default admin password was configured to be read from a `DEFAULT_ADMIN_PASSWORD` environment variable rather than being hardcoded.

## 3. The "Container Failed to Start" Mystery

Even with the fixes, the deployment continued to fail with the "Container failed to start" error and no logs. This indicated a crash very early in the startup process.

### Debugging Steps:

1.  **Isolating the Cause:** We temporarily removed the `alembic upgrade head` and `python init_db.py` commands from the `Dockerfile`. The deployment succeeded, proving the core application was fine and the issue was related to the database connection during startup.
2.  **IAM Permissions:** The first hypothesis was missing permissions.
    *   **Fix:** Added the `Cloud SQL Client` role to the `pxyc-deploy-sa` service account to allow Cloud Run to connect to the Cloud SQL instance.
3.  **Database Connection Logic:** The issue persisted. An investigation of `backend/app/database.py` revealed the application was checking for the `K_SERVICE` environment variable to determine if it was in a production environment. This variable exists in Cloud Run but **not** in the Cloud Build environment where the migrations were running.
    *   **Fix:** Changed the logic to check for the `INSTANCE_CONNECTION_NAME` variable, which is present in both environments.
4.  **Decoupling Migrations (The Final Backend Fix):** When the issue still persisted, we implemented a more robust, industry-standard pattern.
    *   **Fix Part A:** Removed the `alembic upgrade head` command from the `backend/Dockerfile`. The application container is now only responsible for running the app.
    *   **Fix Part B:** Added a new, dedicated `migrate-database` job to the `.github/workflows/deploy.yml` file. This job runs *after* a successful deployment, connects to the database via the Cloud SQL Auth Proxy, and runs the migrations. This provides clear, separate logs for the migration process.
    *   **Fix Part C:** Added the `Secret Manager Secret Accessor` role to the service account so the migration job could fetch the database password.

## 4. Frontend Deployment & Configuration

With the backend deployed, we addressed several issues with the frontend.

1.  **CI Build Failures:** The frontend build was failing because warnings were being treated as errors.
    *   **Fix:** Added `CI=false` to the `npm run build` command in the deployment workflow.
2.  **"Enable JavaScript" Error:** The deployed app showed a blank page with "You need to enable JavaScript...". This meant the `index.html` was loading but couldn't find its asset files.
    *   **Fix:** Added `"homepage": "."` to the `frontend/package.json` file, forcing the build to use relative asset paths.
3.  **Incorrect API URL:** The application was still not working because it was trying to call `http://localhost:8001`.
    *   **Fix:** We configured the `REACT_APP_API_URL` environment variable in the deployment workflow to point to the production backend URL.
4.  **Page Refresh/Routing Errors (Final Challenge):** Refreshing any page other than the root URL resulted in a Google Cloud Storage error (`MissingSecurityHeader` or `AccessDenied`). This is because a static file server doesn't know how to handle client-side routes.
    *   **The Correct Solution:** We implemented a **Google Cloud Load Balancer**.
        1.  Created a **Backend Bucket** pointing to the `pxyc-bucket-1` storage bucket.
        2.  Created a **Backend Service** and **Serverless NEG** pointing to the `pxyc-backend-prod` Cloud Run service.
        3.  Created a **URL Map** with path-based routing: any request starting with `/api/` is sent to the backend service, and all other requests default to the frontend's backend bucket.
        4.  Created an **HTTP Proxy** and a **Forwarding Rule** with a static public IP to make the site accessible.
    *   **Final Code Change:** With the load balancer routing traffic, we updated the frontend API client in `frontend/src/services/api.js` to use a relative `baseURL` (`''`) and removed the now-unnecessary `REACT_APP_API_URL` from the deployment workflow.
