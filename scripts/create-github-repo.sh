#!/bin/bash

# Script to create GitHub repository and push code
# Run this after authenticating with GitHub

echo "==================================="
echo "GitHub Repository Setup Script"
echo "==================================="
echo ""

# Check if gh CLI is installed
if ! command -v gh &> /dev/null; then
    echo "❌ GitHub CLI (gh) is not installed."
    echo ""
    echo "Install it with:"
    echo "  Ubuntu/Debian: sudo apt install gh"
    echo "  macOS: brew install gh"
    echo "  Or visit: https://cli.github.com/"
    echo ""
    echo "After installing, run: gh auth login"
    exit 1
fi

# Check if authenticated
if ! gh auth status &> /dev/null; then
    echo "❌ Not authenticated with GitHub."
    echo ""
    echo "Please run: gh auth login"
    echo "Then run this script again."
    exit 1
fi

echo "✅ GitHub CLI is installed and authenticated"
echo ""

# Create the repository
echo "Creating repository: ASU_CustServiceAi..."
gh repo create ASU_CustServiceAi --public --description "Advanced Customer Service AI with Multi-Agent RAG/CAG System - ASU Project" --source=. --remote=origin --push

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Repository created successfully!"
    echo ""
    echo "Repository URL: https://github.com/$(gh api user -q .login)/ASU_CustServiceAi"
    echo ""
    echo "Pushing FrontEnd branch..."
    git push -u origin FrontEnd
    
    echo ""
    echo "==================================="
    echo "✅ All Done!"
    echo "==================================="
    echo ""
    echo "Your repository is live at:"
    echo "  https://github.com/$(gh api user -q .login)/ASU_CustServiceAi"
    echo ""
    echo "FrontEnd branch: https://github.com/$(gh api user -q .login)/ASU_CustServiceAi/tree/FrontEnd"
    echo ""
else
    echo ""
    echo "❌ Failed to create repository."
    echo "This might be because:"
    echo "  1. A repository with this name already exists"
    echo "  2. Network connectivity issues"
    echo "  3. Permission issues"
    echo ""
    echo "If the repo already exists, you can add it as a remote and push:"
    echo "  git remote add origin git@github.com:YOUR_USERNAME/ASU_CustServiceAi.git"
    echo "  git push -u origin main"
    echo "  git push -u origin FrontEnd"
fi

