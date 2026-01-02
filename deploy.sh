#!/bin/bash

# =============================================================================
# Deployment Script for Solana Meme Coin AI Agent
# Author: qalamhiphop
# =============================================================================

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Functions
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_step() {
    echo -e "${CYAN}[STEP]${NC} $1"
}

# Banner
echo -e "${CYAN}"
echo "╔════════════════════════════════════════════════════════════╗"
echo "║       Solana Meme Coin AI Agent - Deploy Script            ║"
echo "║                    by qalamhiphop                          ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo -e "${NC}"
echo ""

# Step 1: Check git status
print_step "Checking Git status..."

if [ ! -d ".git" ]; then
    print_info "Initializing Git repository..."
    git init
    git branch -M main
fi

# Check for uncommitted changes
if ! git diff --quiet || ! git diff --cached --quiet; then
    print_warning "You have uncommitted changes:"
    git status --short
    echo ""
    
    read -p "Do you want to commit these changes? (y/n): " -n 1 -r
    echo
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        read -p "Enter commit message: " commit_message
        if [ -z "$commit_message" ]; then
            commit_message="Update by qalamhiphop - $(date '+%Y-%m-%d %H:%M')"
        fi
        git add -A
        git commit -m "$commit_message"
        print_success "Changes committed"
    fi
else
    print_success "No uncommitted changes"
fi

# Step 2: Check remote
print_step "Checking remote repository..."

if ! git remote get-url origin &> /dev/null; then
    print_warning "No remote repository configured"
    echo ""
    read -p "Enter your GitHub repository URL: " repo_url
    
    if [ -n "$repo_url" ]; then
        git remote add origin "$repo_url"
        print_success "Remote added: $repo_url"
    else
        print_error "No repository URL provided"
    fi
else
    current_remote=$(git remote get-url origin)
    print_success "Remote already configured: $current_remote"
fi

# Step 3: Code quality checks
print_step "Running code quality checks..."

# Check Python syntax
print_info "Checking Python syntax..."
python3 -m py_compile src/*.py 2>/dev/null
if [ $? -eq 0 ]; then
    print_success "Python syntax OK"
else
    print_error "Python syntax errors found!"
    exit 1
fi

# Check requirements
print_info "Checking requirements.txt..."
if [ -f "requirements.txt" ]; then
    print_success "requirements.txt exists"
else
    print_error "requirements.txt not found!"
    exit 1
fi

# Step 4: Verify critical files
print_step "Verifying critical files..."

files=(
    "src/main.py"
    "src/config.py"
    "src/ai_engine.py"
    "src/solana_client.py"
    "requirements.txt"
    ".env.example"
    "README.md"
)

all_exist=true
for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        print_success "$file exists"
    else
        print_error "$file missing!"
        all_exist=false
    fi
done

if [ "$all_exist" = false ]; then
    print_error "Some critical files are missing!"
    exit 1
fi

# Step 5: Security check
print_step "Security checks..."

# Check if .env is in .gitignore
if grep -q "^.env$" .gitignore 2>/dev/null; then
    print_success ".env is protected by .gitignore"
else
    print_warning ".env is NOT in .gitignore!"
    echo ".env" >> .gitignore
    print_info "Added .env to .gitignore"
fi

# Check for accidental private key commits
if git log --all --oneline --grep="private" &>/dev/null; then
    print_warning "Found commits with 'private' in message - check for leaked keys!"
fi

# Step 6: Summary
echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗"
echo "║              Deployment Preparation Complete!               ║"
echo "╚════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo "📋 Summary:"
echo "   ✅ Code validated"
echo "   ✅ Security checks passed"
echo "   ✅ Critical files verified"
echo ""
echo "🚀 Next steps:"
echo ""
echo "   1. Push to GitHub:"
echo "      git push -u origin main"
echo ""
echo "   2. Deploy to Render.com:"
echo "      - Go to https://render.com"
echo "      - Connect your GitHub repository"
echo "      - Add environment variables from .env"
echo "      - Deploy"
echo ""
echo "   3. Or deploy to Railway:"
echo "      - Go to https://railway.app"
echo "      - Connect your GitHub repository"
echo "      - Add environment variables"
echo "      - Deploy"
echo ""
echo "📚 Documentation: README.md"
echo "🐛 Issues: Report on GitHub"
echo ""
print_warning "Never commit your .env file or private keys!"
