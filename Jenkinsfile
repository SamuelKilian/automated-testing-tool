pipeline {
    agent any

    stages {

        stage('Checkout') {
            steps {
                checkout scm
                echo 'Source code retrieved successfully!!!'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install --upgrade pip
                    .venv/bin/python -m pip install -r requirements.txt
                '''
            }
        }

        stage('Lint') {
            steps {
                sh '.venv/bin/python -m ruff check .'
            }
        }

        stage('Run Database Migrations') {
            steps {
                sh '.venv/bin/python -m alembic upgrade head'
            }
        }

        stage('Run Automated Tests') {
            steps {
                catchError(
                    buildResult: 'FAILURE',
                    stageResult: 'FAILURE',
                    catchInterruptions: false
                ) {
                    sh '''
                        test -n "$INCIDENT_API_BASE_URL"
                        PYTEST_ADDOPTS='--cov-report=xml:coverage.xml' \
                            .venv/bin/python -m runner.test_runner
                    '''
                }
            }
        }

        stage('Publish HTML Report') {
            steps {
                script {
                    def reportLocation = sh(
                        script: '.venv/bin/python -c "from pathlib import Path; from runner.config_loader import load_config; report = Path(load_config().report_output); print(report.parent); print(report.name)"',
                        returnStdout: true
                    ).trim().split('\n')
                    def reportDirectory = reportLocation[0]
                    def reportFile = reportLocation[1]
                    def reportPath = "${reportDirectory}/${reportFile}"

                    if (!fileExists(reportPath)) {
                        echo "HTML report was not generated at ${reportPath}; skipping publication."
                    } else {
                        try {
                            publishHTML(target: [
                                reportDir: reportDirectory,
                                reportFiles: reportFile,
                                reportName: 'Automated Testing Tool Report',
                                keepAll: true,
                                alwaysLinkToLastBuild: true,
                                allowMissing: false
                            ])
                        } catch (NoSuchMethodError missingPlugin) {
                            error(
                                'HTML Publisher plugin is missing. '
                                + 'Install it to publish the HTML report.'
                            )
                        }
                    }
                }
            }
        }
    }
}
