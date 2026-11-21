#!/usr/bin/env bash
# Set up the cloud helper (Ubuntu 24.04 x86_64) with the same tool versions as the laptop:
# SonarQube 25.4.0.105899 Community (Docker, as in the authors' setup), sonar-scanner 8.4.0.16527, Node 22.12.0.
# Run once: bash pipeline/cloud/setup_vm.sh   (idempotent; safe to rerun)
set -euo pipefail
TOOLS="$HOME/scan-data/tools"
mkdir -p "$TOOLS" "$HOME/scan-data/clones"

sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io git python3 python3-requests unzip curl >/dev/null
sudo usermod -aG docker "$USER" || true

# SonarQube's search engine needs these kernel settings (SonarQube docs, Linux requirements)
echo -e "vm.max_map_count=524288\nfs.file-max=131072" | sudo tee /etc/sysctl.d/99-sonarqube.conf >/dev/null
sudo sysctl --system >/dev/null

if ! sudo docker ps -a --format '{{.Names}}' | grep -qx sonarqube; then
  sudo docker run -d --name sonarqube --restart unless-stopped -p 127.0.0.1:9000:9000 \
    --ulimit nofile=131072:131072 --ulimit nproc=8192:8192 \
    -v sonarqube_data:/opt/sonarqube/data -v sonarqube_extensions:/opt/sonarqube/extensions -v sonarqube_logs:/opt/sonarqube/logs \
    sonarqube:25.4.0.105899-community >/dev/null
fi

if [ ! -x "$TOOLS/sonar-scanner/bin/sonar-scanner" ]; then
  curl -fsSL -o /tmp/scanner.zip https://binaries.sonarsource.com/Distribution/sonar-scanner-cli/sonar-scanner-cli-8.4.0.16527-linux-x64.zip
  unzip -q /tmp/scanner.zip -d /tmp/scanner && mv /tmp/scanner/sonar-scanner-* "$TOOLS/sonar-scanner" && rm -rf /tmp/scanner /tmp/scanner.zip
fi

if [ ! -x "$TOOLS/node22/bin/node" ]; then
  curl -fsSL -o /tmp/node.tar.xz https://nodejs.org/dist/v22.12.0/node-v22.12.0-linux-x64.tar.xz
  mkdir -p "$TOOLS/node22" && tar -xJf /tmp/node.tar.xz -C "$TOOLS/node22" --strip-components=1 && rm /tmp/node.tar.xz
fi

if [ ! -d "$HOME/proposal/.git" ]; then
  git clone -q https://github.com/Saheel-Sarker/ClaudeCodeStudy.git "$HOME/proposal"
else
  git -C "$HOME/proposal" pull -q
fi

echo "versions:"
"$TOOLS/sonar-scanner/bin/sonar-scanner" --version 2>/dev/null | grep -E "SonarScanner CLI|Java" || true
"$TOOLS/node22/bin/node" --version
sudo docker inspect --format '{{.Config.Image}}' sonarqube
git --version; python3 --version
