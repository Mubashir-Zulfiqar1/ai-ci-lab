pipeline {
  agent any
  stages {
    stage('Install') {
      steps {
        sh '''
          python3 -m venv .venv || true
          . .venv/bin/activate
          pip install -r requirements.txt
        '''
      }
    }
    stage('Risk Score') {
      steps {
        sh '''
          git fetch origin main:refs/remotes/origin/main
          . .venv/bin/activate
          python ml/generate_history.py
          python ml/train.py
          python ml/predict_risk.py origin/main
          python ml/flaky.py
        '''
        script {
          env.RISK = readFile('risk_level.txt').trim()
        }
      }
    }
    stage('Checks') {
      parallel {
        stage('Lint') {
          steps {
            sh '''
              . .venv/bin/activate
              flake8 app tests ml perf --max-line-length 100
            '''
          }
        }
        stage('Test') {
          steps {
            sh '''
              . .venv/bin/activate
              if [ "$RISK" = "LOW" ]; then
                python -m pytest tests -m core -v
              else
                python -m pytest tests -v
              fi
            '''
          }
        }
      }
    }
    stage('Performance Gate') {
      when { expression { return env.CHANGE_ID != null } }
      steps {
        sh '''
          . .venv/bin/activate
          git checkout origin/main -- app
          python -m perf.measure perf/baseline.json
          git checkout HEAD -- app
          python -m perf.measure perf/current.json
          python perf/perf_gate.py
        '''
      }
    }
  }
  post {
    always {
      archiveArtifacts artifacts: 'risk_comment.md,quarantine.txt', allowEmptyArchive: true
    }
    failure {
      script {
        echo 'Risk report:'
        echo readFile('risk_comment.md')
        echo 'Quarantine list:'
        echo readFile('quarantine.txt')
      }
    }
  }
}
