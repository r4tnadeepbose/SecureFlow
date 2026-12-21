#!/usr/bin/env groovy
/**
 * SecureFlow - Jenkins Declarative Pipeline (CI/CD alternative to GitHub Actions)
 * Mirrors the GitHub Actions security pipeline for teams that use Jenkins.
 */

pipeline {
    agent any

    environment {
        REPORTS_DIR    = 'reports'
        IMAGE_NAME     = 'secureflow-app'
        IMAGE_TAG      = "${env.BUILD_NUMBER}"
        DOCKER_IMAGE   = "${env.IMAGE_NAME}:${env.IMAGE_TAG}"
        GITLEAKS_VERSION = '8.18.0'
        SEMGREP_VERSION  = '1.45.0'
        TRIVY_VERSION    = '0.50.0'
        CHECKOV_VERSION  = '3.0.0'
    }

    options {
        buildDiscarder(logRotator(numToKeepStr: '20'))
        timestamps()
        ansiColor('xterm')
        disableResume()
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh "mkdir -p ${env.REPORTS_DIR}"
            }
        }

        stage('Secret Scanning (Gitleaks)') {
            steps {
                sh '''
                curl -sSL https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/gitleaks_${GITLEAKS_VERSION}_linux_x64.tar.gz \
                  | tar -xz -C /usr/local/bin gitleaks
                gitleaks detect --source . --config .gitleaks.toml \
                  --report-path reports/gitleaks-results.json --report-format json --verbose || true
                '''
            }
        }

        stage('SAST (Semgrep)') {
            steps {
                sh '''
                pip install semgrep==${SEMGREP_VERSION}
                semgrep --config security/semgrep/rules.yml \
                  --json --output reports/semgrep-results.json \
                  --severity ERROR,WARNING application/ || true
                '''
            }
        }

        stage('Dependency Scanning (Trivy)') {
            steps {
                sh '''
                curl -sfL https://aquasecurity.github.io/trivy-repo/install.sh | sh -s -- -b /usr/local/bin ${TRIVY_VERSION}
                trivy fs --skip-dirs .git,reports,node_modules \
                  --format json --output reports/trivy-fs-results.json \
                  --severity CRITICAL,HIGH,MEDIUM,LOW,UNKNOWN . || true
                '''
            }
        }

        stage('IaC Scanning (Checkov)') {
            steps {
                sh '''
                pip install checkov==${CHECKOV_VERSION}
                checkov -d terraform/ -c terraform/checkov.yaml \
                  --framework terraform -o json > reports/checkov-results.json || true
                '''
            }
        }

        stage('Build Docker Image') {
            when { allOf { expression { return true } } }
            steps {
                sh "docker build -t ${DOCKER_IMAGE} -f docker/Dockerfile ."
            }
        }

        stage('Container Scanning (Trivy Image)') {
            steps {
                sh '''
                trivy image --format json --output reports/trivy-image-results.json \
                  --severity CRITICAL,HIGH,MEDIUM,LOW,UNKNOWN ${DOCKER_IMAGE} || true
                '''
            }
        }

        stage('Deploy to Staging') {
            steps {
                sh 'docker-compose -f docker-compose.yml up -d'
                sh 'sleep 15'
                sh 'curl -sf http://localhost:8000/health'
            }
        }

        stage('DAST (OWASP ZAP)') {
            steps {
                sh '''
                docker run --network host --rm \
                  -v $(pwd)/security/zap:/zap/config:ro \
                  -v $(pwd)/reports/zap:/zap/wrk/:rw \
                  ghcr.io/zaproxy/zaproxy:stable \
                  zap-baseline.py -t http://localhost:8000 \
                  -J reports/zap-baseline.json -x reports/zap-report.html || true
                '''
            }
        }

        stage('Security Gate Evaluation') {
            steps {
                script {
                    def rc = sh(
                        script: "python scripts/security_gate.py --policy security/policies/security-policy.yml --reports reports --build ${env.BUILD_NUMBER}",
                        returnStatus: true
                    )
                    if (rc != 0) {
                        error "SECURITY GATE FAILED — build blocked by security policy."
                    }
                }
            }
        }

        stage('Production Deployment (Manual Approval)') {
            steps {
                input message: 'All security gates passed. Approve production deployment?',
                      ok: 'Deploy to Production',
                      submitter: 'security-lead,product-security'
                sh 'echo "Deploying to production..."'
            }
        }
    }

    post {
        always {
            archiveArtifacts allowEmptyArchive: true, artifacts: 'reports/**/*'
            sh 'docker-compose -f docker-compose.yml down --volumes || true'
        }
        failure {
            echo "Pipeline FAILED — see reports/ for details."
        }
        success {
            echo "Pipeline PASSED all security gates."
        }
    }
}
