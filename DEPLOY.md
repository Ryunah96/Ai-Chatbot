# AWS EC2 배포 가이드 (Docker 활용)

이 문서는 AWS EC2 인스턴스(Ubuntu 기준)에서 프로젝트를 Docker를 사용하여 배포하는 방법을 설명합니다.

## 1. AWS EC2 인스턴스 준비
1. **인스턴스 생성**: AWS 콘솔에서 EC2 인스턴스를 생성합니다.
    - **OS**: Ubuntu Server 22.04 LTS 또는 24.04 LTS 추천 (프리티어 가능)
    - **인스턴스 유형**: t2.micro (프리티어) 또는 필요에 따라 상위 등급
2. **보안 그룹(Security Group) 설정**:
    - 인바운드 규칙(Inbound Rules)에 다음 포트를 허용해야 합니다.
        - `SSH (22)`: 내 IP에서만 허용 (권장)
        - `HTTP (80)`: 위치 무관 (Anywhere, 0.0.0.0/0) - 프론트엔드 접속용
        - `Custom TCP (8000)`: 위치 무관 (Anywhere, 0.0.0.0/0) - 백엔드 API 접속용 (필요 시)

## 2. 프로젝트 코드 가져오기
EC2에 SSH로 접속한 후, 깃허브 등에서 프로젝트를 클론하거나 파일을 업로드합니다.

```bash
git clone <YOUR_REPOSITORY_URL>
cd PJT
```
> **참고**: `.env` 파일 등 보안에 민감한 파일은 git에 포함되지 않았을 수 있으므로 직접 생성해야 할 수 있습니다.

## 3. Docker 및 Docker Compose 설치
Ubuntu에서 Docker를 설치하는 명령어입니다.

```bash
# 패키지 업데이트 및 필수 패키지 설치
sudo apt-get update
sudo apt-get install -y ca-certificates curl gnupg

# Docker GPG 키 추가
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

# Docker 리포지토리 설정
echo \
  "deb [arch="$(dpkg --print-architecture)" signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  "$(. /etc/os-release && echo "$VERSION_CODENAME")" stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Docker 엔진 설치
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# 권한 설정 (sudo 없이 docker 사용)
sudo usermod -aG docker $USER
# 로그아웃 후 다시 로그인해야 적용됩니다. (또는 `newgrp docker` 실행)
newgrp docker
```

## 4. 서비스 실행
프로젝트 루트 디렉토리(`docker-compose.yml`이 있는 곳)에서 다음 명령어를 실행합니다.

```bash
# 이미지 빌드 및 컨테이너 실행 (백그라운드)
docker compose up -d --build
```

## 5. 확인 및 문제 해결
- **접속 확인**: 브라우저에서 `http://<EC2-PUBLIC-IP>` 로 접속하여 페이지가 뜨는지 확인합니다.
- **로그 확인**:
    ```bash
    docker compose logs -f
    ```
- **컨테이너 상태 확인**:
    ```bash
    docker compose ps
    ```
- **재시작**:
    ```bash
    docker compose down
    docker compose up -d
    ```
