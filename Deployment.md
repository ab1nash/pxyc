# Pxyc Operational & Deployment Guide

This document provides a comprehensive overview and step-by-step guide for the Pxyc application's deployment, architecture, cost management, and future scaling on Google Cloud Platform (GCP).

**Document Version:** 1.1  
**Last Updated:** September 24, 2025

---

## 1. Architecture Overview

### 1.1. Core Principles
- **Serverless First:** We leverage managed services like Cloud Run and Cloud SQL to minimize infrastructure management and automate scaling.
- **Infrastructure as Code (IaC):** The CI/CD pipeline defined in `.github/workflows/deploy.yml` automates deployments for consistency and reliability.
- **Security by Design:** We use a Zero Trust model with keyless authentication via Workload Identity Federation. All secrets are managed in Google Secret Manager.
- **Cost Control:** The architecture is designed for cost-effectiveness, with strict budget alerts in place.

### 1.2. Cloud Architecture Diagram
The following diagram illustrates the flow of user traffic and the interaction between GCP services.

![cloud architecture](docs/Pxyc_mvp_deployment_arch)

```mermaid
graph TD
    subgraph "User's Browser"
        A[User]
    end

    subgraph "Google Cloud Platform (pxyc-prod)"
        B[Global HTTPS Load Balancer]
        C[Cloud CDN]
        D[Cloud Storage Bucket - Frontend]
        E[Cloud Run - Backend API]
        F[Cloud SQL - PostgreSQL DB]
        G[Secret Manager]
        H[Cloud Speech-to-Text API]
        I[Gemini API]

        subgraph "CI/CD Pipeline (GitHub Actions)"
            J[Push to prod branch] --> K{Build & Deploy};
            K --> L[Build Backend Image --> Push to GCR];
            K --> M[Build Frontend Assets];
            L --> E;
            M --> D;
        end
    end

    A --> B;
    B -- "/api/*" --> E;
    B -- "/* (Default)" --> C;
    C --> D;
    E <--> F;
    E --> G;
    E --> H;
    E --> I;
```

---

## 2. One-Time GCP Setup Guide

This section provides a detailed, step-by-step walkthrough for the initial infrastructure setup. This only needs to be performed once.

### 2.1. Project & Billing
1.  **Create GCP Projects:** Create two projects: `pxyc-prod` and `pxyc-dev`.
2.  **Enable APIs:** In both projects, enable the following APIs: Cloud Run, Cloud Build, Cloud SQL Admin, Secret Manager, Artifact Registry, and IAM.
3.  **Set Up Billing Alerts:**
    *   In **Billing > Budgets & alerts**, create a budget for the `pxyc-prod` project (e.g., $80/month).
    *   Configure email alerts for 50%, 90%, and 100% of the budget.
    *   **Crucially, for the 100% alert, configure the action to disable billing for the project to act as a hard financial stop.**

### 2.2. IAM & Service Accounts (Least Privilege Model)
We use a two-account model for security: one for the running application (Runtime) and one for the deployment process (Deployer).

1.  **Create Runtime Service Account (`pxyc-backend-sa`):**
    *   This account is used by the Cloud Run service itself.
    *   Go to **IAM & Admin > Service Accounts** and create `pxyc-backend-sa`.
    *   Grant it the roles: `Cloud SQL Client` and `Secret Manager Secret Accessor`.

2.  **Create Deployer Service Account (`pxyc-deploy-sa`):**
    *   This account is used by the GitHub Actions workflow.
    *   Create `pxyc-deploy-sa`.
    *   Grant it the roles: `Cloud Run Admin`, `Cloud Build Editor`, `Service Usage Consumer`, `Storage Admin`, `Viewer`, and `Compute Network Admin`. The `Compute Network Admin` role is for the final cache invalidation step.

3.  **Grant "Act As" Permission:**
    *   Find the **Runtime** account (`pxyc-backend-sa`) in the Service Accounts list.
    *   Go to its **Permissions** tab and click **Grant Access**.
    *   **New principal:** Add the **Deployer** account (`pxyc-deploy-sa@...`).
    *   **Role:** Assign the `Service Account User` role. This allows the deployer to launch new Cloud Run versions *as* the runtime account.

4.  **Grant Build Trigger Permission:**
    *   The **Deployer** (`pxyc-deploy-sa`) also needs permission to trigger builds *as* the default Cloud Build service account.
    *   In the main **IAM** page, find the principal with the email `[PROJECT_NUMBER]@cloudbuild.gserviceaccount.com` (you may need to check "Include Google-provided role grants").
    *   Edit this principal, and add the **Deployer** account (`pxyc-deploy-sa@...`) to the **`Service Account User`** role.

### 2.3. Workload Identity Federation (Keyless Authentication)
This securely connects GitHub Actions to GCP.

1.  **Create a WIF Pool:**
    *   Go to **IAM & Admin > Workload Identity Federation**.
    *   Create a pool (e.g., `pxyc-github-pool`).
2.  **Create an OIDC Provider:**
    *   **Issuer (URL):** `https://token.actions.githubusercontent.com`
    *   **Attribute mapping:** `google.subject`: `assertion.sub`, `attribute.actor`: `assertion.actor`, `attribute.repository`: `assertion.repository`.
    *   **Attribute condition:** `assertion.repository == 'your-github-username/pxyc'`. Using `assertion.repository` is critical to avoid errors.
3.  **Connect the Deployer Service Account:**
    *   Grant access to the **`pxyc-deploy-sa`** service account for principals where the `Repository` attribute matches your repository name (`your-github-username/pxyc`).
4.  **Copy the Provider Name:**
    *   Navigate back to the provider details page and copy the full provider name in the format: `projects/PROJECT_NUMBER/locations/global/workloadIdentityPools/POOL_NAME/providers/PROVIDER_NAME`. This is needed for the `deploy.yml` file.

### 2.4. Database & Secrets
1.  **Create Cloud SQL Instance:**
    *   In **Databases > SQL**, create a **PostgreSQL** instance. Start with a small machine type (`db-g1-small`).
    *   Note the **Instance connection name** from the instance's overview page.
2.  **Create Secrets in Secret Manager:**
    *   Go to **Security > Secret Manager**.
    *   Create the following secrets:
        *   `pxyc-db-password`: The password for your Cloud SQL user.
        *   `app-secret-key`: A long, random string for signing application sessions (`openssl rand -hex 32`).
        *   `discord-webhook-url`: For error alerting.

### 2.5. Cloud Storage Bucket for Frontend
1.  **Create Bucket:**
    *   Go to **Cloud Storage > Buckets**. Create a bucket with a **globally unique name** (e.g., `pxyc-frontend-prod-bucket-12345`).
    *   Location: Same region as your Cloud Run service.
    *   **Access control:** Uncheck "Enforce public access prevention on this bucket".
2.  **Grant Public Read-Only Access:**
    *   Go to the bucket's **Permissions** tab.
    *   Click **Grant Access**.
    *   **New principals:** `allUsers`.
    *   **Role:** `Storage Object Viewer`.
    *   This allows the public (and Cloud CDN) to *view* files but not list or modify them.

---

## 3. CI/CD & Deployment Process

### 3.1. How to Deploy
The deployment process is fully automated. **A merge to the `prod` branch is a deployment to production.**

1.  Ensure your `main` branch is up-to-date and stable.
2.  Create a pull request from `main` into `prod`. This PR serves as a "release candidate."
3.  After the PR is approved, merge it.
4.  Merging triggers the GitHub Action defined in `.github/workflows/deploy.yml`.

### 3.2. Configuring the `deploy.yml` Workflow File
Before the first deployment, the `env` block and deployment steps in `.github/workflows/deploy.yml` must be filled out with the resource names created during the GCP setup.

---

## 4. Budget & Cost Management

The architecture is designed to operate under a target budget of **$100 / month**.

### 4.1. Estimated Monthly Costs

| Service | Component | Estimated Monthly Cost | Notes |
| :--- | :--- | :--- | :--- |
| **Infrastructure** | **Cloud SQL (PostgreSQL)** | ~$40 | Main fixed cost for a `db-g1-small` instance. |
| | **Load Balancer & CDN**| ~$20 | Fixed cost for the forwarding rule and data processing. |
| | **Cloud Run** | ~$5 | Covered mostly by free tier; scales to zero. |
| | **Other Infra** | <$2 | Cloud Storage, Logging, etc. (within free tier). |
| **AI Workload** | **Speech-to-Text** | ~$50 | Primary AI cost driver. Based on ~2,400 minutes/month. |
| | **Gemini Flash API** | <$1 | Negligible cost for document and web parsing. |
| **Subtotal** | | **~ $118 USD** | |
| **Action Plan**| **Limit initial transcription usage**| **-$30** | Limiting transcription to ~1,000 mins/month brings total cost down. |
| **Estimated Total**| | **~ $88 USD / month**| |

### 4.2. Cost Control Measures
- **GCP Budgets:** An **$80/month** budget is set up in the GCP Billing account for the production project.
- **Billing Alerts:** Email alerts are configured for 50%, 90%, and 100% of the budget. It is recommended to configure the 100% alert to disable billing to prevent overruns.

---

## 5. Immediate Next Steps & Future Scaling

### 5.1. Configure the Global Load Balancer
The final piece of the infrastructure is a Global External HTTPS Load Balancer. This provides a single, static IP for the application, handles routing for the frontend and backend, and enables the use of a CDN.

This can be done in two ways:

#### A) Automated Setup (Recommended)
A script has been created to automate the entire process.

1.  **Prerequisites:** Ensure you have `gcloud` installed and authenticated (`gcloud auth login`) and have set the correct project (`gcloud config set project pxyc-prod`).
2.  **Run the script:**
    ```bash
    ./setup_load_balancer.sh
    ```
3.  The script will provision all the necessary components. It may take 5-10 minutes for the new IP address to become fully active.

#### B) Manual Setup in GCP Console
1.  **Create Backend Bucket (Frontend):**
    *   Go to **Network Services > Load Balancing > Backends**.
    *   Create a **Backend Bucket** named `pxyc-frontend-backend-bucket`.
    *   Select the Cloud Storage bucket `pxyc-bucket-1`.
    *   Enable **Cloud CDN**.
2.  **Create Backend Service (API):**
    *   Create a **Backend Service** named `pxyc-api-backend-service`.
    *   Backend type: `Serverless network endpoint group`.
    *   Protocol: `HTTP`.
    *   In the "Backends" section, create a new **Serverless NEG**. Select your `pxyc-backend-prod` Cloud Run service.
3.  **Configure Routing (URL Map):**
    *   Go to the **Routing** tab in the Load Balancing section.
    *   Create a **URL map** named `pxyc-frontend-url-map`.
    *   Set the **Default backend** to be the `pxyc-frontend-backend-bucket`.
    *   Add a **Path rule**: For the path `/api/*`, route traffic to the `pxyc-api-backend-service`.
4.  **Create Frontend (HTTP Proxy & IP):**
    *   Go to the **Frontend** tab.
    *   Create a new frontend configuration.
    *   Protocol: `HTTP` (you can configure HTTPS later by adding a certificate).
    *   Create a new **global static IP address** (e.g., `pxyc-frontend-static-ip`).
    *   Ensure this frontend configuration uses the URL map created in the previous step.
5.  **Review and Create:** Finalize the creation of the load balancer.

### 5.2. Finalize CI/CD
After the load balancer is created and you have a static IP, you can optionally enable CDN cache invalidation for faster frontend updates.
1.  Get the **URL map name** (`pxyc-frontend-url-map`).
2.  Uncomment the final "Invalidate CDN Cache" step in `.github/workflows/deploy.yml` and add the URL map name.

### 5.3. Future Scaling Recommendations
This architecture is designed to scale from 10 to 1000+ users with minimal changes.

- **Database Scaling:**
    - **Vertical:** The Cloud SQL instance size (`db-g1-small`) can be increased with zero downtime in the GCP console.
    - **Horizontal:** For very high read traffic, configure cross-region read replicas.
- **Backend Scaling (Cloud Run):**
    - **Concurrency:** Adjust the `--concurrency` setting in the `gcloud run deploy` command to control how many requests each container instance handles simultaneously.
    - **Max Instances:** Increase the `--max-instances` setting if you anticipate very high traffic spikes. The default is 100.
- **Multi-Region Deployment:**
    - For high availability and lower latency for a global user base, the architecture can be replicated in another region (e.g., `us-west1`).
    - The Global Load Balancer will automatically route users to the nearest healthy region.
    - This would require setting up cross-region replication for the Cloud SQL database.
- **Cost Optimization:**
    - As traffic grows, monitor the **Cloud Run CPU utilization**. If it's consistently low, you can configure CPU to be "only allocated during request processing" to save costs.
