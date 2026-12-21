# 🖥️ Jenkins Demo Guide – Show This in Your Interview

Run Jenkins locally on your machine to demonstrate the full CI/CD pipeline.

## Step 1: Start Jenkins

Open PowerShell in `C:\Users\boser\Downloads\SecureFlow` and run:

```powershell
docker-compose -f docker-compose.jenkins.yml up -d
```

Wait ~2 minutes for Jenkins to start, then open your browser:

**http://localhost:8080**

Default admin password: Check the container logs:
```powershell
docker logs secureflow-jenkins 2>&1 | Select-String "Alphanumeric"
```

---

## Step 2: Install Required Plugins

Once Jenkins is unlocked, install these plugins via **Manage Jenkins → Plugins → Available plugins**:

| Plugin | Why |
|--------|-----|
| GitHub | Webhooks & repo integration |
| Pipeline | Declarative pipeline support |
| Docker | Build & run containers |
| Docker Pipeline | Docker commands in Jenkinsfile |
| HTML Publisher | Show scan reports |
| JSON Publisher | Show security scan results |
| Slack Notifications | Build failure alerts |

Then click **Install without restart**, then **Restart Jenkins**.

---

## Step 3: Create the Pipeline Job

1. Click **New Item**
2. Name it: `SecureFlow-Pipeline`
3. Select: **Pipeline**
4. Click **OK**

### Configure the job:

| Field | Value |
|-------|-------|
| **Definition** | Pipeline script from SCM |
| **SCM** | Git |
| **Repository URL** | `https://github.com/r4tnadeepbose/SecureFlow.git` |
| **Credentials** | (Add your GitHub token if private repo) |
| **Branches to build** | `*/main` |
| **Script Path** | `Jenkinsfile` |

5. Click **Save**

---

## Step 4: Run the Pipeline

Click **Build Now** on the left sidebar.

You will see the pipeline stages:

```
┌─────────────────────────────────────────┐
│  SecureFlow-Pipeline #1                 │
├─────────────────────────────────────────┤
│  1. ✅ Checkout                         │
│  2. ✅ Secret Scanning (Gitleaks)       │
│  3. ✅ SAST (Semgrep)                   │
│  4. ✅ Dependency Scanning (Trivy)      │
│  5. ✅ IaC Scanning (Checkov)           │
│  6. ✅ Build Docker Image               │
│  7. ✅ Container Scanning (Trivy Image) │
│  8. ✅ Deploy to Staging                │
│  9. ✅ DAST (OWASP ZAP)                 │
│ 10. ✅ Security Gate Evaluation         │
│ 11. ⏸ Production Deployment (Waiting)   │
└─────────────────────────────────────────┘
```

---

## Step 5: Show "Build Failed" (Security Gate in Action)

To demonstrate what happens when a vulnerability is found:

1. Edit `application/backend/main.py` and add a hardcoded key:
   ```python
   AWS_SECRET_KEY = "AKIAIOSFODNN7EXAMPLE"
   ```
2. Commit and push:
   ```powershell
   git add .
   git commit -m "Demo: expose secret key"
   git push
   ```
3. Go back to Jenkins → You'll see the pipeline turn **RED** at the **Secret Scanning (Gitleaks)** stage.
4. Click on the failed stage → **Console Output** shows exactly which secret was found.

> **Interview line:** *"See here? The build is blocked because Gitleaks detected a hardcoded AWS key. Nothing deploys until it's removed."*

---

## Step 6: Show "Build Passed"

1. Remove the hardcoded key from `main.py`
2. Commit and push again
3. Jenkins pipeline turns **GREEN** across all 11 stages
4. Click **Production Deployment** → It waits for **manual approval**
5. Click **Proceed** → Production deployment simulated

> **Interview line:** *"All security gates passed. The build is eligible for production, but it requires manual approval from the security lead — that's RBAC in action."*

---

## Step 7: Show Scan Reports in Jenkins

After a build runs, click on the build number → **Left sidebar**:

| Report | Where to find it |
|--------|-----------------|
| Gitleaks results | **Gitleaks Report** link |
| Semgrep results | **JSON Report** link |
| Checkov results | **JSON Report** link |
| Trivy results | **JSON Report** link |
| ZAP report | **HTML Report** link |

---

## Step 8: Stop Jenkins (when demo is done)

```powershell
docker-compose -f docker-compose.jenkins.yml down
```

---

## Interview Script (What to Say)

> "Here's Jenkins running locally. I've configured a pipeline that pulls from my GitHub repo. When I push code, it automatically runs Gitleaks for secrets, Semgrep for SAST, Trivy for dependencies, Checkov for infrastructure, and ZAP for DAST.
>
> If ANY stage finds a vulnerability — like a hardcoded key or a public S3 bucket — the build turns red and blocks deployment. Only when all gates pass does it reach production, and even then it requires manual approval.
>
> Let me show you what a blocked build looks like..." [demonstrate failed build]

---

## Files in Your Repo

| File | Purpose |
|------|---------|
| `Jenkinsfile` | The declarative pipeline definition |
| `docker-compose.jenkins.yml` | Local Jenkins runner for demos |
| `security/policies/security-policy.yml` | The rules that block builds |
| `scripts/security_gate.py` | The engine that evaluates all scans |
| `.gitleaks.toml` | Secret scanning rules |
| `security/semgrep/rules.yml` | SAST rules |
| `security/zap/config.yaml` | DAST configuration |
| `terraform/checkov.yaml` | IaC scanning rules |
