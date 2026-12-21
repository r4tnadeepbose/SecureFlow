#!/usr/bin/env groovy
/**
 * SecureFlow - Jenkins Declarative Pipeline
 * =========================================
 * Full DevSecOps pipeline with Maven build lifecycle,
 * PMD code analysis, distributed builds, Jenkins security,
 * Git integration, and security gates.
 *
 * Build Lifecycle: validate → compile → test → package → install → deploy
 * Security Gates: Gitleaks → Semgrep → Trivy SCA → Checkov IaC → Trivy Image → OWASP ZAP DAST
 */

pipeline {
    agent any

    environment {
        // Maven settings
        MAVEN_OPTS = '-Dmaven.repo.local=/workspace/.m2/repository'
        MAVEN_VERSION = '3.9.6'

        // Tool versions
        GITLEAKS_VERSION = '8.18.0'
        SEMGREP_VERSION = '1.45.0'
        TRIVY_VERSION = '0.50.0'
        CHECKOV_VERSION = '3.0.0'
        PMD_VERSION = '7.0.0'

        // Docker & Registry
        DOCKER_IMAGE = 'secureflow-app'
        DOCKER_TAG = "${env.BUILD_NUMBER}"
        REGISTRY = 'ghcr.io'

        // Security Gate
        SECURITY_POLICY = 'security/policies/security-policy.yml'
        REPORTS_DIR = 'reports'

        // Slack / Notification
        SLACK_CHANNEL = '#secureflow-devsecops'
    }

    agent {
        label 'master && secureflow-agent'  // Distributed build - runs on labeled agent
    }

    options {
        buildDiscarder(logRotator(numToKeepStr: '20'))
        timestamps()
        ansiColor('xterm')
        disableResume()
        durabilityHint('PERFORMANCE_OPTIMIZED')
        // Jenkins Security: restrict who can run
        quietPeriod(5)
    }

    triggers {
        // GitHub webhook trigger - triggers on push
        githubPush()
        // Poll SCM every 5 minutes as fallback
        pollSCM('*/5 * * * *')
    }

    stages {
        // =========================================================================
        // STAGE 1: Git Checkout (Version Control System)
        // =========================================================================
        stage('Git Checkout') {
            steps {
                echo '[GIT] Initializing Git repository checkout...'
                checkout scm
                echo '[GIT] Working directory: ' + pwd()
                echo '[GIT] Staging area prepared for commit'
                sh 'git log --oneline -5'
                sh 'git branch -a'
                sh 'git status'
            }
        }

        // =========================================================================
        // STAGE 2: Maven Validate
        // =========================================================================
        stage('Maven Validate') {
            steps {
                echo '[MAVEN] Validate phase - checking project structure...'
                sh "mvn -version"
                sh "mvn validate -B -e"
            }
        }

        // =========================================================================
        // STAGE 3: Maven Compile
        // =========================================================================
        stage('Maven Compile') {
            steps {
                echo '[MAVEN] Compile phase - compiling source code...'
                sh "mvn compile -B -e"
            }
        }

        // =========================================================================
        // STAGE 4: Code Review - PMD Static Analysis
        // =========================================================================
        stage('Code Review - PMD Analysis') {
            steps {
                echo '[PMD] Running source code analysis...'
                sh "mvn pmd:check -Dpmd.version=${PMD_VERSION} -B -e || true"
            }
            post {
                always {
                    // Publish PMD report
                    publishHTML(target: [
                        allowMissing: false,
                        alwaysLinkToLastBuild: true,
                        keepAll: true,
                        reportDir: 'target/pmd',
                        reportFiles: 'pmd.html',
                        reportName: 'PMD Code Analysis'
                    ])
                }
            }
        }

        // =========================================================================
        // STAGE 5: Maven Test (Unit Tests)
        // =========================================================================
        stage('Maven Test') {
            steps {
                echo '[MAVEN] Test phase - running unit tests...'
                sh "mvn test -B -e"
            }
            post {
                always {
                    // Publish test results
                    junit testResults: '**/target/surefire-reports/*.xml', allowEmptyResults: true
                }
            }
        }

        // =========================================================================
        // STAGE 6: Code Coverage
        // =========================================================================
        stage('Code Coverage') {
            steps {
                echo '[COVERAGE] Generating code coverage report...'
                sh "mvn test -B -e"
            }
            post {
                always {
                    // Publish coverage (Jacoco or Cobertura would be configured here)
                    publishHTML(target: [
                        allowMissing: true,
                        alwaysLinkToLastBuild: true,
                        keepAll: true,
                        reportDir: 'target/site/jacoco',
                        reportFiles: 'index.html',
                        reportName: 'Code Coverage Report'
                    ])
                }
            }
        }

        // =========================================================================
        // STAGE 7: Maven Package
        // =========================================================================
        stage('Maven Package') {
            steps {
                echo '[MAVEN] Package phase - packaging application...'
                sh "mvn package -B -e -DskipTests"
            }
            post {
                always {
                    archiveArtifacts allowEmptyArchive: true, artifacts: 'target/*.jar'
                }
            }
        }

        // =========================================================================
        // STAGE 8: Secret Scanning (Gitleaks)
        // =========================================================================
        stage('Secret Scanning (Gitleaks)') {
            steps {
                echo '[GITLEAKS] Scanning for exposed secrets...'
                sh '''
                curl -sSL https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/gitleaks_${GITLEAKS_VERSION}_linux_x64.tar.gz \
                  | tar -xz -C /usr/local/bin gitleaks
                gitleaks detect --source . --config .gitleaks.toml \
                  --report-path reports/gitleaks-results.json --report-format json --verbose || true
                '''
            }
            post {
                always {
                    publishJSONReport 'Gitleaks Secret Scan', 'reports/gitleaks-results.json'
                }
            }
        }

        // =========================================================================
        // STAGE 9: SAST (Semgrep)
        // =========================================================================
        stage('SAST (Semgrep)') {
            steps {
                echo '[SEMgrep] Running Static Application Security Testing...'
                sh '''
                pip install semgrep==${SEMGREP_VERSION}
                semgrep --config security/semgrep/rules.yml \
                  --json --output reports/semgrep-results.json \
                  --severity ERROR,WARNING application/ || true
                '''
            }
            post {
                always {
                    publishJSONReport 'Semgrep SAST', 'reports/semgrep-results.json'
                }
            }
        }

        // =========================================================================
        // STAGE 10: SCA - Dependency Scanning (Trivy)
        // =========================================================================
        stage('Dependency Scanning (Trivy SCA)') {
            steps {
                echo '[TRIVY] Scanning dependencies for known CVEs...'
                sh '''
                curl -sfL https://aquasecurity.github.io/trivy-repo/install.sh | sh -s -- -b /usr/local/bin ${TRIVY_VERSION}
                trivy fs --skip-dirs .git,reports,node_modules \
                  --format json --output reports/trivy-fs-results.json \
                  --severity CRITICAL,HIGH,MEDIUM,LOW,UNKNOWN . || true
                '''
            }
            post {
                always {
                    publishJSONReport 'Trivy Dependency Scan', 'reports/trivy-fs-results.json'
                }
            }
        }

        // =========================================================================
        // STAGE 11: IaC Scanning (Checkov)
        // =========================================================================
        stage('IaC Scanning (Checkov)') {
            steps {
                echo '[CHECKOV] Scanning Terraform infrastructure...'
                sh '''
                pip install checkov==${CHECKOV_VERSION}
                checkov -d terraform/ -c terraform/checkov.yaml \
                  --framework terraform -o json > reports/checkov-results.json || true
                '''
            }
            post {
                always {
                    publishJSONReport 'Checkov IaC Scan', 'reports/checkov-results.json'
                }
            }
        }

        // =========================================================================
        // STAGE 12: Maven Install
        // =========================================================================
        stage('Maven Install') {
            steps {
                echo '[MAVEN] Install phase - installing to local repository...'
                sh "mvn install -B -e -DskipTests"
            }
        }

        // =========================================================================
        // STAGE 13: Build Docker Image
        // =========================================================================
        stage('Build Docker Image') {
            when {
                allOf {
                    expression { return securityGatePassed('secret', 'sast', 'dependency', 'iac') }
                }
            }
            steps {
                echo '[DOCKER] Building container image...'
                sh '''
                docker build -t ${DOCKER_IMAGE}:${DOCKER_TAG} -f docker/Dockerfile .
                docker tag ${DOCKER_IMAGE}:${DOCKER_TAG} ${DOCKER_IMAGE}:latest
                '''
            }
        }

        // =========================================================================
        // STAGE 14: Container Scanning (Trivy Image)
        // =========================================================================
        stage('Container Scanning (Trivy Image)') {
            steps {
                echo '[TRIVY IMAGE] Scanning container image for vulnerabilities...'
                sh '''
                trivy image --format json --output reports/trivy-image-results.json \
                  --severity CRITICAL,HIGH,MEDIUM,LOW,UNKNOWN \
                  ${DOCKER_IMAGE}:${DOCKER_TAG} || true
                '''
            }
            post {
                always {
                    publishJSONReport 'Trivy Container Scan', 'reports/trivy-image-results.json'
                }
            }
        }

        // =========================================================================
        // STAGE 15: Maven Deploy
        // =========================================================================
        stage('Maven Deploy') {
            when {
                expression { return securityGatePassed('container') }
            }
            steps {
                echo '[MAVEN] Deploy phase - deploying to repository...'
                sh "mvn deploy -B -e -DskipTests"
            }
        }

        // =========================================================================
        // STAGE 16: Deploy to Staging
        // =========================================================================
        stage('Deploy to Staging') {
            when {
                expression { return securityGatePassed('container') }
            }
            steps {
                echo '[STAGING] Deploying to staging environment...'
                sh '''
                docker-compose -f docker-compose.yml up -d --build
                sleep 15
                curl -sf http://localhost:8000/health || exit 1
                '''
            }
        }

        // =========================================================================
        // STAGE 17: DAST (OWASP ZAP)
        // =========================================================================
        stage('DAST (OWASP ZAP)') {
            steps {
                echo '[ZAP] Running Dynamic Application Security Testing...'
                sh '''
                docker run --network host --rm \
                  -v $(pwd)/security/zap:/zap/config:ro \
                  -v $(pwd)/reports/zap:/zap/wrk/:rw \
                  ghcr.io/zaproxy/zaproxy:stable \
                  zap-baseline.py -t http://localhost:8000 \
                  -J reports/zap-baseline.json \
                  -x reports/zap-report.html \
                  -r reports/zap-report.html \
                  -g generated.conf || true
                '''
            }
            post {
                always {
                    publishHTML 'OWASP ZAP DAST Report', 'reports/zap-report.html'
                }
            }
        }

        // =========================================================================
        // STAGE 18: Security Gate Evaluation
        // =========================================================================
        stage('Security Gate Evaluation') {
            steps {
                echo '[GATE] Evaluating security policy...'
                script {
                    def gateResult = sh(
                        script: "python scripts/security_gate.py --policy ${env.SECURITY_POLICY} --reports ${env.REPORTS_DIR} --build ${env.BUILD_NUMBER}",
                        returnStatus: true
                    )
                    if (gateResult != 0) {
                        error "SECURITY GATE FAILED: Build blocked by security policy. See reports/security-gate-report.json"
                    }
                }
            }
        }

        // =========================================================================
        // STAGE 19: Production Deployment (Manual Approval)
        // =========================================================================
        stage('Production Deployment') {
            when {
                expression { return true }
            }
            steps {
                echo '[PROD] Waiting for manual approval...'
                input message: 'All security gates passed. Approve production deployment?',
                      ok: 'Deploy to Production',
                      submitter: 'security-lead,product-security'
                echo '[PROD] Deploying to production environment...'
                sh '''
                echo "Deploying ${DOCKER_IMAGE}:${DOCKER_TAG} to production..."
                # kubectl apply -f k8s/
                # terraform apply -auto-approve
                '''
            }
        }
    }

    // =========================================================================
    // POST-PIPELINE ACTIONS
    // =========================================================================
    post {
        always {
            archiveArtifacts allowEmptyArchive: true, artifacts: 'reports/**/*'
            // Clean up staging environment
            sh "docker-compose -f docker-compose.yml down --volumes || true"
            // Send notification
            slackSend(channel: '${SLACK_CHANNEL}', color: 'warning',
                message: "SecureFlow Build #${env.BUILD_NUMBER} completed - ${currentBuild.result}")
        }
        failure {
            slackSend(channel: '${SLACK_CHANNEL}', color: 'danger',
                message: "*SecureFlow Build #${env.BUILD_NUMBER} FAILED*\n<${env.BUILD_URL}|Open Jenkins>")
        }
        success {
            slackSend(channel: '${SLACK_CHANNEL}', color: 'good',
                message: "*SecureFlow Build #${env.BUILD_NUMBER} PASSED all security gates*\n<${env.BUILD_URL}|Open Jenkins>")
        }
        unstable {
            slackSend(channel: '${SLACK_CHANNEL}', color: 'warning',
                message: "*SecureFlow Build #${env.BUILD_NUMBER} UNSTABLE*\n<${env.BUILD_URL}|Open Jenkins>")
        }
        aborted {
            slackSend(channel: '${SLACK_CHANNEL}', color: 'warning',
                message: "*SecureFlow Build #${env.BUILD_NUMBER} ABORTED*\n<${env.BUILD_URL}|Open Jenkins>")
        }
        cleanup {
            // Clean workspace after build
            deleteDir()
        }
    }
}

/**
 * Helper: check whether earlier stages passed (used in `when` expressions).
 */
def securityGatePassed(String... stages) {
    stages.each { s ->
        if (env["STAGE_${s.toUpperCase()}_PASS"] != "true") {
            return false
        }
    }
    return true
}

/**
 * Publish JSON report to Jenkins.
 */
def publishJSONReport(String title, String path) {
    step([$class: 'JSONPublisher', jsonReportFiles: [
        [jsonReportFile: path, jsonReportTitle: title, jsonReportCategory: 'Security']
    ]])
}

/**
 * Publish HTML report to Jenkins.
 */
def publishHTML(String title, String path) {
    step([$class: 'HTMLPublisher', reportDir: new File(path).parent,
        reportFiles: new File(path).name, reportTitle: title,
        keepAll: true, alwaysLinkToLastBuild: true])
}
