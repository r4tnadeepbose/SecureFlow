# AppSec for Beginners - Learn SAST, SCA & DAST

## Focus

This guide helps **absolute beginners** understand:
- What **SAST**, **SCA**, and **DAST** are
- Why we need *all three*
- How security tools actually find vulnerabilities
- How attackers exploit insecure applications
- How developers should fix issues

You will **build**, **scan**, **attack** a real application.

---

## Core Concepts (Before Touching Tools)

### What is SAST?
**Static Application Security Testing**
- Scans **source code**
- Does **not** run the application
- Finds insecure coding patterns
- Best used **early** (IDE / Pull Requests)

Examples:
- Hardcoded secrets
- SQL injection patterns
- Command execution risks
- Insecure Deserialization (pickle)
- Arbitrary Code Execution (eval/exec)
- Unsafe YAML Loading (yaml.load)
- Path Traversal (tarfile.extractall)
- Insecure SSL/TLS (verify=False)
- Weak Cryptography (MD5/SHA1 usage)
- Insecure Temp Files (tempfile.mktemp)

### What is SCA?
**Software Composition Analysis**
- Scans **dependencies**
- Matches versions against **known CVEs**
- Answers: *"Are we using vulnerable packages?"*

> Even perfect code can be insecure because of vulnerable libraries.

### What is DAST?
**Dynamic Application Security Testing**
- Attacks a **running application**
- No access to source code
- Simulates real attackers
- Finds **exploitable vulnerabilities**

---

## Why We Need All Three

| Tool | Code | Dependencies | Running App |
|----|----|----|----|
| SAST | ✅ | ❌ | ❌ |
| SCA | ❌ | ✅ | ❌ |
| DAST | ❌ | ❌ | ✅ |

👉 **No single tool is enough.**

---

## Lab Overview

We will:
1. Build a vulnerable Python app
2. Run **SAST** using SonarQube
3. Run **SCA** using pip-audit / Trivy
4. Run **DAST** using OWASP ZAP
5. Compare findings
6. Understand how to fix them

---

## 🏗️ Project Structure

```
06-Application-Security/
├── app.py
├── requirements.txt
├── sonar-projects.properties
└── README.md
```

---

## Step 1: Vulnerable Application

### app.py

See `app.py` — contains intentional vulnerabilities:
- SQL injection via f-string (`/user` endpoint)
- Arbitrary Code Execution via `eval()` (`/admin/calc` endpoint)
- Debug mode enabled (`app.run(debug=True)`)

---

## Step 2: Vulnerable Dependencies

### requirements.txt

```
flask==1.0
requests==2.19.1
```

Intentionally outdated versions with known CVEs.

---

## Step 3: SAST with SonarQube

### Start SonarQube

```bash
docker run -d -p 9000:9000 --name sonarqube sonarqube:9.9-community
```

Open http://localhost:9000  
Login: `admin / admin`

### sonar-projects.properties

See `sonar-projects.properties`:
```
sonar.projectKey=vulnerable-python-app
sonar.projectName=Vulnerable Python App
sonar.sources=.
sonar.language=py
sonar.python.version=3
```

### Install Sonar Scanner

Follow: https://docs.sonarsource.com/sonarqube-server/10.8/analyzing-source-code/scanners/sonarscanner

### Run Scan

```bash
sonar-scanner -Dsonar.host.url=http://localhost:9000 -Dsonar.login=<TOKEN>
```

### Expected Findings
- Hardcoded secrets
- SQL injection risks
- Command injection risks
- Debug mode enabled

---

## Step 4: SCA with pip-audit / Trivy

### pip-audit

```bash
pip install pip-audit
pip-audit -r requirements.txt
```

### Trivy (filesystem)

```bash
trivy fs --severity CRITICAL,HIGH,MEDIUM .
```

### Expected Findings
- Vulnerable Flask version
- Vulnerable Requests version

---

## Step 5: Run the App

```bash
pip install -r requirements.txt
python app.py
```

Application runs at http://localhost:5000

---

## Step 6: DAST with OWASP ZAP

Run the vulnerable app, then scan it with ZAP:

```bash
docker run --rm \
  -v "$(pwd):/zap/wrk" \
  ghcr.io/zaproxy/zaproxy:stable \
  zap-baseline.py \
  -t http://localhost:5000 \
  -r zap-report.html
```

Or via ZAP UI:
```bash
docker run -it \
  -p 8080:8080 \
  ghcr.io/zaproxy/zaproxy:stable \
  zap-webswing.sh
```

Open: http://localhost:8080/zap

---

## Compare Results

| Issue | SAST | SCA | DAST |
|----|----|----|----|
| Hardcoded Secret | ✅ | ❌ | ❌ |
| Vulnerable Library | ❌ | ✅ | ❌ |
| SQL Injection | ✅ | ❌ | ✅ |
| Command Injection | ✅ | ❌ | ✅ |

---

## 🛠️ What to Fix Next

- Use parameterized SQL queries
- Remove `eval()` — never eval user input
- Move secrets to environment variables / Vault
- Upgrade dependencies (`flask`, `requests`)
- Disable debug mode

Re-run scans and observe improvements 🚀
