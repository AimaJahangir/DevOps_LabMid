pipeline {
    agent any
    triggers { githubPush() }
    options { disableConcurrentBuilds() }
    environment {
        TAG = "${env.BUILD_NUMBER}"
        T1 = "assignhub-test-docker-${env.BUILD_NUMBER}"
        T2 = "assignhub-test-compose-${env.BUILD_NUMBER}"
    }
    stages {
        stage('Docker versions') {
            steps {
                sh 'docker version'
                sh 'docker compose version'
                sh 'rm -rf reports && mkdir reports'
            }
        }
        stage('Build') {
            steps { sh 'docker build -t assignhub:$TAG .' }
        }
        stage('Test with Docker') {
            steps {
                sh '''
                    rc=0
                    docker run --name "$T1" assignhub:$TAG python scripts/run_junit.py /tmp/results.xml || rc=$?
                    docker cp "$T1":/tmp/results.xml reports/docker.xml || true
                    exit $rc
                '''
            }
        }
        stage('Test with Compose') {
            steps {
                sh '''
                    rc=0
                    docker compose run --name "$T2" test || rc=$?
                    docker cp "$T2":/tmp/results.xml reports/compose.xml || true
                    exit $rc
                '''
            }
        }
        stage('Push to Docker Hub') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub',
                        usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
                    sh '''
                        echo "$DH_PASS" | docker login -u "$DH_USER" --password-stdin
                        docker tag assignhub:$TAG "$DH_USER/assignhub:$GIT_COMMIT"
                        docker push "$DH_USER/assignhub:$GIT_COMMIT"
                        docker logout
                    '''
                }
            }
        }
        stage('Deploy') {
            steps { sh 'docker compose up -d --no-build portal' }
        }
        stage('Verify health') {
            steps {
                sh '''
                    for i in $(seq 1 30); do
                        id=$(docker compose ps -q portal)
                        state=$(docker inspect -f '{{.State.Health.Status}}' "$id")
                        if [ "$state" = "healthy" ]; then
                            docker compose exec -T portal python -c "import urllib.request as u; print('HTTP', u.urlopen('http://127.0.0.1:8000/').status)"
                            exit 0
                        fi
                        sleep 2
                    done
                    echo "Portal did not become healthy"
                    exit 1
                '''
            }
        }
    }
    post {
        always {
            sh 'docker rm -f "$T1" "$T2" >/dev/null 2>&1 || true'
            junit testResults: 'reports/*.xml', allowEmptyResults: true
        }
    }
}
