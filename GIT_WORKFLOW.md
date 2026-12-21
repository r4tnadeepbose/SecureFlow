# Git Version Control System - Complete Guide
# ============================================
# This document explains the Git concepts implemented in SecureFlow,
# including VCS types, Git lifecycle, and all Git operations.

## 1. Version Control System (VCS)

A Version Control System tracks changes to files over time so you can
recall specific versions later.

### Types of VCS

| Type | Description | Example |
|------|-------------|---------|
| **Local VCS** | Simple database on local disk | RCS |
| **Centralized VCS** | Single server stores all versions | Subversion (SVN), CVS, Perforce |
| **Distributed VCS** | Every developer has full repo copy | Git, Mercurial, Bazaar |

### Centralized vs Distributed VCS

| Aspect | Centralized (SVN) | Distributed (Git) |
|--------|-------------------|-------------------|
| Repository location | Central server only | Every developer's machine |
| Network dependency | Required for most operations | Not required for local ops |
| Speed | Slower (network round trips) | Faster (local operations) |
| Backup | Single point of failure | Every clone is a backup |
| Branching | Heavy, slow | Light, fast |
| Offline work | Not possible | Fully supported |

SecureFlow uses **Distributed VCS (Git)**.

---

## 2. Git Lifecycle

The Git lifecycle describes how files move through different states:

```
Untracked ───────────┐
                     │
                     ▼
Modified (Working Dir) ──┐
                         │ git add
                         ▼
Staged (Index/Staging) ──┐
                         │ git commit
                         ▼
Committed (Repository) ──┐
                         │ git push
                         ▼
Remote Repository (GitHub)
```

### States Explained

| State | Description | Command |
|-------|-------------|---------|
| **Untracked** | File exists but Git doesn't track it | `git status` shows in red |
| **Modified** | File changed but not staged | `git add <file>` |
| **Staged** | File marked for next commit | `git commit` |
| **Committed** | Data stored in local Git database | `git push origin <branch>` |
| **Pushed** | Changes sent to remote repository | `git pull` (to get remote changes) |

---

## 3. Working Directory vs Staging Area vs Commit

### Working Directory
- Also called **Working Tree**
- Where you actively modify files
- Not yet tracked by Git for changes
- Command: `git status` shows changes here

### Staging Area (Index)
- Intermediate area between Working Directory and Commit
- Files here are prepared for the next commit
- Command: `git add <file>` moves files here
- Command: `git diff --cached` shows staged changes

### Commit
- Permanent snapshot of staged changes
- Stored in local `.git` directory
- Has unique SHA-1 hash
- Command: `git commit -m "message"`
- Command: `git log` shows commit history

---

## 4. Git Initialization

```bash
# Initialize a new Git repository
git init

# Creates .git/ directory with:
# - config: Repository configuration
# - HEAD: Points to current branch
# - objects/: Stores all objects (commits, trees, blobs)
# - refs/: Stores branches and tags
# - logs/: Reference logs

# Check if initialized
git status

# Clone existing repository
git clone https://github.com/r4tnadeepbose/SecureFlow.git
```

---

## 5. Essential Git Operations

### Stage (Add)
```bash
# Stage a specific file
git add application/backend/main.py

# Stage all changes
git add .

# Unstage a file
git reset HEAD application/backend/main.py
```

### Commit
```bash
# Commit staged changes
git commit -m "Fix: remove hardcoded secrets"

# Amend last commit
git commit --amend -m "Updated message"
```

### Branch
```bash
# Create new branch
git checkout -b feature/security-gate

# List branches
git branch -a

# Switch branch
git checkout main

# Delete branch
git branch -d feature/security-gate
```

### Checkout
```bash
# Switch to existing branch
git checkout main

# Create and switch to new branch
git checkout -b hotfix/critical-fix

# Discard working directory changes
git checkout -- application/backend/main.py
```

### Fetch
```bash
# Download objects from remote without merging
git fetch origin

# See what changed without merging
git log HEAD..origin/main --oneline

# Fetch all remotes
git fetch --all
```

### Merge Branches
```bash
# Merge feature branch into current branch
git checkout main
git merge feature/security-gate

# Merge with no fast-forward (creates merge commit)
git merge --no-ff feature/security-gate

# Abort merge on conflict
git merge --abort
```

### Rebase
```bash
# Rebase feature branch onto main
git checkout feature/security-gate
git rebase main

# Interactive rebase (squash commits)
git rebase -i HEAD~3

# Abort rebase
git rebase --abort
```

### Merge vs Rebase

| Aspect | Merge | Rebase |
|--------|-------|--------|
| History | Preserves chronological order | Rewrites history linearly |
| Merge commit | Creates one | No merge commit |
| Use case | Feature branches | Clean linear history |
| Risk | Lower (non-destructive) | Higher (rewrites history) |

---

## 6. Git Workflow in SecureFlow

```
Developer Workstation              GitHub                  CI (GitHub Actions)
─────────────                      ────────                 ────────
git init                            │                              │
git add .                           │                              │
git commit                          │                              │
                                    │                              │
git push origin main ─────────────► │                              │
                                    │ Webhook                      │
                                    │ ◄─────────────────────────── │
                                    │                              │
                                    │                              │  Pipeline runs:
                                    │                              │  Gitleaks → Semgrep →
                                    │                              │  Trivy → Checkov → Gate
                                    │                              │
                                    │ ◄──── Build Status ────────── │
                                    │                              │
git pull origin main ─────────────► │                              │
```

---

## 7. Git Commands Cheat Sheet

| Operation | Command |
|-----------|---------|
| Initialize repo | `git init` |
| Clone repo | `git clone <url>` |
| Check status | `git status` |
| Stage file | `git add <file>` |
| Commit | `git commit -m "msg"` |
| View log | `git log --oneline` |
| Create branch | `git checkout -b <branch>` |
| Switch branch | `git checkout <branch>` |
| Fetch remote | `git fetch origin` |
| Pull changes | `git pull origin main` |
| Push changes | `git push origin main` |
| Merge branch | `git merge <branch>` |
| Rebase branch | `git rebase <branch>` |
| Discard changes | `git checkout -- <file>` |
| View diff | `git diff` |
| View staged diff | `git diff --cached` |
