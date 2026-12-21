# Jenkins Security Configuration
# ================================
# This document explains Jenkins security implementation in SecureFlow,
# including distributed builds, agent security, and access control.

## 1. Jenkins Security Overview

Jenkins security consists of:
- **Authentication**: Who can access Jenkins
- **Authorization**: What they can do
- **Agent Security**: Secure communication between master and agents
- **Secret Management**: Handling credentials securely
- **Pipeline Security**: Restricting pipeline execution

---

## 2. Jenkins Authentication Methods

| Method | Description | Use Case |
|--------|-------------|----------|
| **Jenkins' own user database** | Internal user store | Small teams |
| **LDAP** | Corporate directory integration | Enterprise |
| **GitHub OAuth** | GitHub account authentication | Open source teams |
| **SAML** | Enterprise SSO | Large organizations |

### Enable Security in Jenkins
1. **Manage Jenkins** → **Configure Global Security**
2. Check **Enable security**
3. Select **Security Realm** (e.g., GitHub, LDAP)
4. Select **Authorization** (e.g., Matrix-based, Role-Based)

---

## 3. Jenkins Authorization Strategies

| Strategy | Description |
|----------|-------------|
| **Anyone can do anything** | No security (not recommended) |
| **Legacy mode** | Deprecated, admin-only |
| **Matrix-based security** | Per-user/per-group permissions |
| **Role-Based Strategy** | Roles assigned to users/groups |
| **Project-based Matrix** | Per-project permissions |

### Recommended Matrix Configuration

| User/Group | Job Create | Job Configure | Job Run | Job Delete | SCM Checkout | Overall Read |
|------------|------------|---------------|---------|------------|--------------|--------------|
| Admin | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Developer | ❌ | ❌ | ✅ (own jobs) | ❌ | ✅ | ✅ |
| Security Team | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ |
| Auditor | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ |
| Anonymous | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |

---

## 4. Distributed Builds in Jenkins

### Architecture

```
Jenkins Master (Controller)
├── Schedules jobs
├── Stores configuration
├── Serves web UI
└── Delegates builds to agents

Jenkins Agents (Nodes/Slaves)
├── Agent 1: secureflow-agent-1 (Linux, Docker)
├── Agent 2: secureflow-agent-2 (Windows, .NET)
└── Agent 3: secureflow-agent-3 (macOS, iOS)
```

### Configure Agent in Jenkinsfile

```groovy
agent {
    label 'secureflow-agent && linux'  // Runs on agents with both labels
}
```

### Node Label Configuration
1. **Manage Jenkins** → **Manage Nodes and Clouds**
2. **New Node** → Permanent Agent
3. Set **Label**: `secureflow-agent`, `docker`, `java11`
4. Launch method: JNLP or SSH

### Benefits of Distributed Builds
- Parallel execution across multiple machines
- Isolation of build environments
- Platform-specific builds (Windows, Linux, macOS)
- Resource isolation (CPU, memory)
- Fault tolerance (if one agent fails, others continue)

---

## 5. Jenkins Security Best Practices

### 5.1 Credential Management
- Store secrets in Jenkins Credentials Provider
- Never hardcode passwords in Jenkinsfile
- Use `withCredentials` to bind secrets to variables

```groovy
withCredentials([usernamePassword(credentialsId: 'docker-hub', usernameVariable: 'DOCKER_USER', passwordVariable: 'DOCKER_PASS')]) {
    sh "docker login -u $DOCKER_USER -p $DOCKER_PASS"
}
```

### 5.2 Pipeline Security
- Restrict who can run pipelines
- Use `when` conditions for conditional execution
- Sandbox Groovy scripts
- Disable dangerous steps for untrusted users

### 5.3 SSH Key Management
```bash
# Generate SSH key for Jenkins agent
ssh-keygen -t rsa -b 4096 -f /var/lib/jenkins/.ssh/id_rsa

# Copy public key to agent
ssh-copy-id -i /var/lib/jenkins/.ssh/id_rsa.pub user@agent-host

# Configure in Jenkins: Manage Jenkins → Credentials → SSH Username with private key
```

### 5.4 CSRF Protection
- Enable **Prevent Cross Site Request Forgery exploits**
- Configure crumb issuer for API access
- Use `Jenkins-Crumb` header in API calls

```bash
# Get crumb for API calls
curl -u user:token http://jenkins:8080/crumbIssuer/api/json
```

### 5.5 Audit Logging
- Enable audit trail in **Manage Jenkins** → **Configure Global Security**
- Track: login, logout, job changes, credential access
- Store logs securely (SIEM integration)

---

## 6. Jenkins Plugins for SecureFlow

| Plugin | Purpose |
|--------|---------|
| **GitHub** | Webhooks, PR status, repo integration |
| **Pipeline** | Declarative pipeline support |
| **Docker** | Build and run containers |
| **Docker Pipeline** | Docker commands in pipeline |
| **HTML Publisher** | Publish HTML reports |
| **JSON Publisher** | Publish JSON scan results |
| **JUnit** | Publish test results |
| **Slack Notifications** | Build status notifications |
| **Credentials Binding** | Secure secret injection |
| **Role-Based Authorization** | Fine-grained permissions |
| **Audit Trail** | Security audit logging |

### Install Plugins via CLI
```bash
java -jar jenkins-cli.jar -s http://localhost:8080 install-plugin github pipeline docker workflow-aggregator htmlpublisher jsonpublisher junit slack credentials-binding role-strategy audit-trail
```

---

## 7. Jenkins Security Checklist

- [ ] Enable security (Authentication + Authorization)
- [ ] Disable anonymous access
- [ ] Use strong admin password
- [ ] Configure CSRF protection
- [ ] Store secrets in Jenkins Credentials
- [ ] Use HTTPS for Jenkins URL
- [ ] Restrict agent-to-master communication
- [ ] Enable audit logging
- [ ] Regular security updates
- [ ] Backup Jenkins home directory
