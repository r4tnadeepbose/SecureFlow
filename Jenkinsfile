#!/usr/bin/env groovy
/**
 * SecureFlow - Jenkins Declarative Pipeline
 * =========================================
 * Primary CI/CD orchestrator for SecureFlow.
 * Build lifecycle: validate -> compile -> test -> package -> install -> deploy
 * Security gates: Gitleaks -> Semgrep -> Trivy SCA -> Checkov -> Trivy Image -> OWASP ZAP
 *
 * Design note: scanners emit JSON reports. The Security Gate stage evaluates those reports
 * against security/policies/security-policy.yml and fails the build on policy violations.
 * Scanner execution failures must also fail the pipeline (no silent pass).
 */

pipeline {
    agent any

    environment {
        MAVEN_OPTS = '-Dmaven.repo.local=.m2/repository'
        GITLEAKS_VERSION = '8.18.0'
        SEMGREP_VERSION = '1.45.0'
        TRIVY_VERSION = '0.50.0'
        CHECKOV_VERSION = '3.0.0'

        DOCKER_IMAGE = 'secureflow-app'
        DOCKER_TAG = "${env.BUILD_NUMBER ?: 'local'}"

        SECURITY_POLICY = 'security/policies/security-policy.yml'
        REPORTS_DIR = 'reports'
    }

    options {
        buildDiscarder(logRotator(numToKeepStr: '20'))
        timestamps()
        disableConcurrentBuilds()
    }

    triggers {
        githubPush()
        pollSCM('H/5 * * * *')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'mkdir -p reports'
                sh 'git log --oneline -5 || true'
            }
        }

        stage('Gate Unit Tests') {
            steps {
                sh 'python3 -m pip install pyyaml >/dev/null || true'
                sh 'python3 -m unittest discover -s tests -v'
            }
        }

        stage('Maven Validate') {
            steps {
                sh 'mvn -B -e validate'
            }
        }

        stage('Maven Compile') {
            steps {
                sh 'mvn -B -e compile'
            }
        }

        stage('PMD Analysis') {
            steps {
                // PMD is advisory in this demo; report is archived for review.
                sh 'mvn -B -e pmd:pmd || true'
            }
            post {
                always {
                    archiveArtifacts allowEmptyArchive: true, artifacts: 'target/site/pmd.html,target/pmd.xml'
                }
            }
        }

        stage('Maven Test') {
            steps {
                sh 'mvn -B -e test'
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: '**/target/surefire-reports/*.xml'
                }
            }
        }

        stage('Maven Package') {
            steps {
                sh 'mvn -B -e package -DskipTests'
            }
            post {
                always {
                    archiveArtifacts allowEmptyArchive: true, artifacts: 'target/*.jar'
                }
            }
        }

        stage('Secret Scan (Gitleaks)') {
            steps {
                sh '''
                  set -e
                  mkdir -p reports
                  curl -sSL https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/gitleaks_${GITLEAKS_VERSION}_linux_x64.tar.gz \
                    | tar -xz -C /usr/local/bin gitleaks
                  # Non-zero can mean findings; we let the gate decide severity.
                  # But if no report was produced, fail (scanner execution failure).
                  set +e
                  gitleaks detect --source . --config .gitleaks.toml \
                    --report-path reports/gitleaks-results.json --report-format json --verbose
                  rc=$?
                  set -e
                  if [ ! -s reports/gitleaks-results.json ]; then
                    echo "Gitleaks did not produce a report (exit $rc)"; exit ${rc:-1}
                  fi
                '''
            }
            post {
                always {
                    archiveArtifacts allowEmptyArchive: true, artifacts: 'reports/gitleaks-results.json'
                }
            }
        }

        stage('SAST (Semgrep)') {
            steps {
                sh '''
                  set -e
                  mkdir -p reports
                  pip install semgrep==${SEMGREP_VERSION}
                  set +e
                  semgrep --config security/semgrep/rules.yml \
                    --json --output reports/semgrep-results.json \
                    --severity ERROR,WARNING application/ 06-Application-Security/
                  rc=$?
                  set -e
                  if [ ! -s reports/semgrep-results.json ]; then
                    echo "Semgrep did not produce a report (exit $rc)"; exit ${rc:-1}
                  fi
                '''
            }
            post {
                always {
                    archiveArtifacts allowEmptyArchive: true, artifacts: 'reports/semgrep-results.json'
                }
            }
        }

        stage('SCA (Trivy FS)') {
            steps {
                sh '''
                  set -e
                  mkdir -p reports
                  curl -sfL https://raw.githubusercontent.com/aquasecurity/trivy/main/contrib/install.sh | sh -s -- -b /usr/local/bin v${TRIVY_VERSION}
                  set +e
                  trivy fs --skip-dirs .git,reports,node_modules,target \
                    --format json --output reports/trivy-fs-results.json                     --severity CRITICAL,HIGH,MEDIUM,LOW,UNKNOWN .
                  rc=$?
                  set -e
                  if [ ! -s reports/trivy-fs-results.json ]; then
                    echo "Trivy FS did not produce a report (exit $rc)"; exit ${rc:-1}
                  fi
                '''
            }
            post {
                always {
                    archiveArtifacts allowEmptyArchive: true, artifacts: 'reports/trivy-fs-results.json'
                }
            }
        }

        stage('IaC Scan (Checkov)') {
            steps {
                sh '''
                  set -e
                  mkdir -p reports
                  pip install checkov==${CHECKOV_VERSION}
                  set +e
                  checkov -d terraform/ --framework terraform -o json > reports/checkov-results.json
                  rc=$?
                  set -e
                  if [ ! -s reports/checkov-results.json ]; then
                    echo "Checkov did not produce a report (exit $rc)"; exit ${rc:-1}
                  fi
                '''
            }
            post {
                always {
                    archiveArtifacts allowEmptyArchive: true, artifacts: 'reports/checkov-results.json'
                }
            }
        }

        stage('Security Gate (Pre-Container)') {
            steps {
                sh '''
                  python3 -m pip install pyyaml >/dev/null
                  python3 scripts/security_gate.py --policy ${SECURITY_POLICY} --reports ${REPORTS_DIR} --build ${BUILD_NUMBER:-local}
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                sh '''
                  docker build -t ${DOCKER_IMAGE}:${DOCKER_TAG} -f docker/Dockerfile .
                  docker tag ${DOCKER_IMAGE}:${DOCKER_TAG} ${DOCKER_IMAGE}:latest
                '''
            }
        }

        stage('Container Scan (Trivy Image)') {
            steps {
                sh '''
                  set -e
                  mkdir -p reports
                  set +e
                  trivy image --format json --output reports/trivy-image-results.json \
                    --severity CRITICAL,HIGH,MEDIUM,LOW,UNKNOWN \
                    ${DOCKER_IMAGE}:${DOCKER_TAG}
                  rc=$?
                  set -e
                  if [ ! -s reports/trivy-image-results.json ]; then
                    echo "Trivy image did not produce a report (exit $rc)"; exit ${rc:-1}
                  fi
                '''
            }
            post {
                always {
                    archiveArtifacts allowEmptyArchive: true, artifacts: 'reports/trivy-image-results.json'
                }
            }
        }

        stage('Deploy to Staging') {
            steps {
                sh '''
                  docker compose -f docker-compose.yml up -d --build
                  sleep 15
                  curl -sf http://localhost:8000/health
                '''
            }
        }

        stage('DAST (OWASP ZAP Baseline)') {
            steps {
                sh '''
                  set -e
                  mkdir -p reports
                  set +e
                  docker run --network host --rm \
                    -v $(pwd)/reports:/zap/wrk/:rw \
                    ghcr.io/zaproxy/zaproxy:stable \
                    zap-baseline.py -t http://localhost:8000 \
                    -J zap-baseline.json -r zap-report.html -w zap-report.md
                  rc=$?
                  set -e
                  if [ ! -s reports/zap-baseline.json ]; then
                    echo "ZAP did not produce a report (exit $rc)"; exit ${rc:-1}
                  fi
                '''
            }
            post {
                always {
                    archiveArtifacts allowEmptyArchive: true, artifacts: 'reports/zap-baseline.json,reports/zap-report.html,reports/zap-report.md'
                }
            }
        }

        stage('Security Gate (Final)') {
            steps {
                sh '''
                  python3 scripts/security_gate.py --policy ${SECURITY_POLICY} --reports ${REPORTS_DIR} --build ${BUILD_NUMBER:-local}
                '''
            }
        }

        stage('Production Deployment (Manual Approval)') {
            steps {
                input message: 'Security gates passed. Approve deployment to the target environment?', ok: 'Approve'
                sh '''
                  echo "Deployment step is intentionally environment-specific."
                  echo "For this portfolio demo, approved artifact/image: ${DOCKER_IMAGE}:${DOCKER_TAG}"
                  echo "Real deployment would use: kubectl apply -f k8s/ (or terraform apply) with approved credentials."
                '''
            }
        }
    }

    post {
        always {
            archiveArtifacts allowEmptyArchive: true, artifacts: 'reports/**/*'
            sh 'docker compose -f docker-compose.yml down --volumes || true'
        }
    }
}
