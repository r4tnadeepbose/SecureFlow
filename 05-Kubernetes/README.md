# Kubernetes Security

## Prerequisites

- Docker installed
- kubectl installed
- kind installed

Check versions:
```bash
docker --version
kubectl version --client
kind version
```

## Cluster Setup (kind)

```bash
kind create cluster --name k8s-security
kubectl get nodes
```

---

## 1. Namespaces

### What is a Namespace?

A namespace is a **logical isolation boundary** inside a Kubernetes cluster.

Namespaces help with:
- Team or project separation
- Applying security controls (RBAC, NetworkPolicy, quotas)

> Kubernetes security always starts with namespaces.

### Hands-On

```bash
kubectl create namespace secureflow-staging
kubectl get namespaces
```

Key takeaway: Namespaces do NOT provide security by default — you layer RBAC, NetworkPolicy, and quotas on top.

---

## 2. RBAC (Role-Based Access Control)

### What is RBAC?

RBAC controls **who can do what** in a Kubernetes cluster.

RBAC answers:
- Who? → User / ServiceAccount
- What? → Verbs (get, list, create, delete)
- On what? → Resources (pods, secrets, deployments)
- Where? → Namespace or cluster

### RBAC Components

- **Role**: Permissions within a namespace
- **ClusterRole**: Permissions cluster-wide
- **RoleBinding**: Binds Role to a subject
- **ClusterRoleBinding**: Binds ClusterRole to a subject

### Hands-On

```bash
# Create a ServiceAccount
kubectl create serviceaccount secureflow-app-sa -n secureflow-staging

# Apply Role + RoleBinding (see role.yaml, rolebinding.yaml)
kubectl apply -f 05-Kubernetes/role.yaml
kubectl apply -f 05-Kubernetes/rolebinding.yaml

# Verify permissions
kubectl auth can-i get secrets \
  --as=system:serviceaccount:secureflow-staging:secureflow-app-sa \
  -n secureflow-staging
# Expected: yes

kubectl auth can-i delete secrets \
  --as=system:serviceaccount:secureflow-staging:secureflow-app-sa \
  -n secureflow-staging
# Expected: no
```

Least privilege: the app ServiceAccount can only `get/list/watch` configmaps and secrets in its own namespace.

---

## 3. Network Policies

### What is a NetworkPolicy?

By default, **all pods can talk to all pods**.

NetworkPolicy allows:
- Deny all traffic by default
- Explicitly allow required traffic

> NetworkPolicy is zero-trust networking for Kubernetes.

### Important Note (kind)

kind supports NetworkPolicy only if a CNI like Calico is installed:

```bash
kubectl apply -f https://raw.githubusercontent.com/projectcalico/calico/v3.27.0/manifests/calico.yaml
```

### Hands-On

```bash
kubectl apply -f 05-Kubernetes/networkpolicy.yaml
```

The policy:
- Allows ingress only from the ingress namespace on port 8000
- Allows egress only to the DB pod on port 5432 and DNS (port 53)
- Denies everything else (default-deny)

---

## 4. Kyverno (Policy as Code)

### What is Kyverno?

Kyverno is a **Kubernetes-native policy engine** that can validate, mutate, and generate resources using YAML.

### Install

```bash
kubectl apply --server-side -f https://github.com/kyverno/kyverno/releases/latest/download/install.yaml
```

### Hands-On: Enforce No Latest Tag

```bash
kubectl apply -f 05-Kubernetes/kyverno-policy.yaml
```

Test:
```bash
kubectl run bad-pod --image=nginx:latest -n secureflow-staging   # should FAIL
kubectl run good-pod --image=nginx:1.25 -n secureflow-staging    # should succeed
```

---

## 5. Secret Management

### Why Secrets Matter

Never:
- Hardcode passwords
- Commit secrets to Git

Kubernetes Secrets store sensitive data safely (base64 encoded — **not encryption**).

### Hands-On

```bash
kubectl create secret generic db-secret \
  --from-literal=username=admin \
  --from-literal=password=StrongPassword123 \
  -n secureflow-staging

kubectl apply -f 05-Kubernetes/secret.yaml
```

Best practices:
- Combine Secrets + RBAC
- Restrict secret access per namespace
- Never expose secrets via logs
- Avoid storing plain Kubernetes Secrets in Git

---

## 6. Git-Safe Secret Management (External Secrets Operator)

### The Real Problem

Kubernetes Secrets are **not safe to store in Git** (base64 is not encryption).

Real teams need:
- GitOps-friendly workflows
- Secrets stored **outside** the cluster
- Automatic sync into Kubernetes

### What is External Secrets Operator (ESO)?

ESO allows Kubernetes to read secrets from external secret stores and inject them as native Kubernetes Secrets.

Common backends: AWS Secrets Manager, HashiCorp Vault, Azure Key Vault.

### High-Level Flow

1. Secret is stored securely in Vault
2. Git contains only a reference (ExternalSecret) — not the secret
3. ESO syncs the secret into Kubernetes
4. Pods consume it like a normal Secret

Git stays clean. Secrets stay safe.

### Install

```bash
helm repo add external-secrets https://charts.external-secrets.io
helm repo update
```

See `05-Kubernetes/vault-deployment.yaml` and `05-Kubernetes/external-secret.yaml`.

### Consume the Secret

Pods consume it like any Kubernetes Secret:

```yaml
env:
  - name: DB_USER
    valueFrom:
      secretKeyRef:
        name: db-secret
        key: username
```

---

## Cleanup

```bash
kind delete cluster --name k8s-security
```
