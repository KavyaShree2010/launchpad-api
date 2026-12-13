#!/bin/bash
# Install Terraform in AWS CloudShell (Amazon Linux) into ~/bin, which persists between sessions.
set -euo pipefail

VERSION="1.10.5"
ARCH="$(uname -m | sed 's/x86_64/amd64/; s/aarch64/arm64/')"
if command -v terraform >/dev/null && terraform version | grep -q "v${VERSION}"; then
  echo "Terraform ${VERSION} already installed."
  exit 0
fi

mkdir -p "$HOME/bin"
cd /tmp
curl -fsSLo terraform.zip "https://releases.hashicorp.com/terraform/${VERSION}/terraform_${VERSION}_linux_${ARCH}.zip"
unzip -o -q terraform.zip -d "$HOME/bin"
rm terraform.zip
grep -q 'HOME/bin' "$HOME/.bashrc" || echo 'export PATH="$HOME/bin:$PATH"' >> "$HOME/.bashrc"
export PATH="$HOME/bin:$PATH"
terraform version
echo "Done. If 'terraform' isn't found, run:  source ~/.bashrc"
