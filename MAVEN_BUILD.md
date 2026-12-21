# Maven Build Lifecycle - Complete Guide
# ========================================
# This document explains the Maven build lifecycle phases implemented
# in SecureFlow and how they integrate with Jenkins.

## 1. Maven Build Lifecycle Phases

Maven has a standard build lifecycle with well-defined phases. Each phase
represents a stage in the build process.

### Default Lifecycle Phases (in order)

| Phase | Description | Goal |
|-------|-------------|------|
| **validate** | Validate project is correct and all info available | Check POM, validate config |
| **compile** | Compile source code | `maven-compiler-plugin:compile` |
| **test** | Run unit tests | `maven-surefire-plugin:test` |
| **package** | Package compiled code into JAR/WAR | `maven-jar-plugin:jar` |
| **install** | Install package into local repository | `maven-install-plugin:install` |
| **deploy** | Deploy to remote repository | `maven-deploy-plugin:deploy` |

### Additional Phases

| Phase | Description |
|-------|-------------|
| **process-resources** | Copy resources to output directory |
| **process-classes** | Post-process compiled classes |
| **generate-test-sources** | Generate test source code |
| **process-test-sources** | Process test source code |
| **test-compile** | Compile test source code |
| **integration-test** | Run integration tests |
| **verify** | Run checks to verify package is valid |
| **clean** | Clean up target directory |

---

## 2. Maven Commands

```bash
# Validate project structure
mvn validate

# Compile source code
mvn compile

# Run unit tests
mvn test

# Package into JAR/WAR
mvn package

# Install to local repository (~/.m2/repository)
mvn install

# Deploy to remote repository
mvn deploy

# Clean build directory
mvn clean

# Run specific plugin goal
mvn pmd:check

# Run with specific profile
mvn install -Psecurity-scan

# Skip tests
mvn install -DskipTests

# Offline mode
mvn install -o

# Show debug output
mvn install -X
```

---

## 3. Maven Phases Implemented in SecureFlow

The `pom.xml` configures these phases:

### Phase 1: validate
- Maven checks project structure and POM validity
- PMD plugin runs security ruleset check
- Command: `mvn validate`

### Phase 2: compile
- Java source code compiled to bytecode
- Uses `maven-compiler-plugin`
- Command: `mvn compile`

### Phase 3: test
- JUnit 5 unit tests executed
- Uses `maven-surefire-plugin`
- Test reports in `target/surefire-reports/`
- Command: `mvn test`

### Phase 4: package
- Compiled code packaged into JAR
- Uses `maven-jar-plugin`
- Output: `target/secureflow-app-1.0.0.jar`
- Command: `mvn package`

### Phase 5: install
- JAR installed to local Maven repository
- Makes it available for other projects
- Command: `mvn install`

### Phase 6: deploy
- JAR deployed to remote repository
- Requires repository credentials in `settings.xml`
- Command: `mvn deploy`

---

## 4. Maven PMD Integration

PMD is a source code analyzer that finds potential bugs and bad practices.

### Configuration in pom.xml
- Runs during `validate` phase
- Checks security, best practices, design, error-prone rulesets
- `failOnViolation=true` blocks build on violations

### Running PMD
```bash
# Run PMD check
mvn pmd:check

# View PMD report
open target/pmd/pmd.html

# Run with security ruleset only
mvn pmd:check -Drulesets=category/java/security.xml
```

---

## 5. Maven + Jenkins Integration

The Jenkinsfile integrates Maven phases into pipeline stages:

| Jenkins Stage | Maven Phase | Command |
|---------------|-------------|---------|
| Maven Validate | validate | `mvn validate` |
| Maven Compile | compile | `mvn compile` |
| Code Review (PMD) | validate | `mvn pmd:check` |
| Maven Test | test | `mvn test` |
| Code Coverage | test | `mvn test` |
| Maven Package | package | `mvn package` |
| Maven Install | install | `mvn install` |
| Maven Deploy | deploy | `mvn deploy` |

### Trigger Dependencies
- Poll SCM: `*/5 * * * *` (every 5 minutes)
- GitHub webhook: Push events trigger build
- Downstream projects can be triggered on success

---

## 6. Maven settings.xml

```xml
<settings>
  <servers>
    <server>
      <id>secureflow-repo</id>
      <username>deploy-user</username>
      <password>{encrypted-password}</password>
    </server>
  </servers>
  <profiles>
    <profile>
      <id>secureflow</id>
      <activation><activeByDefault>true</activation></activation>
      <repositories>
        <repository>
          <id>central</id>
          <url>https://repo.maven.apache.org/maven2</url>
        </repository>
      </repositories>
    </profile>
  </profiles>
</settings>
```
