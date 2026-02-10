#!/bin/bash
# Script để push code lên GitHub
# Chạy: bash push_to_github.sh

echo "=== BanDoc LightRAG GitHub Push Script ==="
echo ""

# Kiểm tra gh CLI
if ! command -v gh &> /dev/null; then
    echo "Đang cài gh CLI..."
    conda install -y -c conda-forge gh 2>/dev/null || pip install gh
fi

# Login
echo "1. Đang đăng nhập GitHub..."
echo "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" | gh auth login --with-token

# Setup git
git config --global user.name "dmhung1508"
git config --global user.email "dinhhung15082004gtc@gmail.com"

# Config credential helper
git config --global credential.helper cache

# Push
echo "2. Đang push code..."
git remote remove bandoc 2>/dev/null
git remote add bandoc https://github.com/dmhung1508/BanDoc_LightRAG.git

git push bandoc main --force

if [ $? -eq 0 ]; then
    echo "✅ Push thành công!"
    echo "URL: https://github.com/dmhung1508/BanDoc_LightRAG"
else
    echo "❌ Push thất bại."
    echo ""
    echo "Cách khác: Tạo classic token và push thủ công:"
    echo "1. Vào: https://github.com/settings/tokens/new"
    echo "2. Chọn 'Tokens (classic)' ở sidebar trái"
    echo "3. Tạo token với scope 'repo'"
    echo "4. Chạy:"
    echo "   git remote set-url bandoc https://YOUR_TOKEN@github.com/dmhung1508/BanDoc_LightRAG.git"
    echo "   git push bandoc main --force"
fi
