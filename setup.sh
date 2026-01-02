#!/bin/bash

# =============================================================================
# Setup Script for Solana Meme Coin AI Agent
# Author: qalamhiphop
# =============================================================================

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions for colored output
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

# Banner
echo -e "${BLUE}"
echo "╔════════════════════════════════════════════════════════════╗"
echo "║       Solana Meme Coin AI Agent - Setup Script             ║"
echo "║                    by qalamhiphop                          ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo -e "${NC}"
echo ""

# Check Python version
print_info "Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 10 ]); then
    print_error "Python 3.10+ required. You have: $PYTHON_VERSION"
    print_info "Please install Python 3.10 or higher."
    exit 1
fi

print_success "Python version: $PYTHON_VERSION"

# Check if pip is installed
if ! command -v pip &> /dev/null; then
    print_error "pip is not installed. Please install pip first."
    exit 1
fi

print_success "pip is available"

# Create virtual environment
print_info "Creating virtual environment..."
if [ -d "venv" ]; then
    print_warning "Virtual environment already exists. Removing old one..."
    rm -rf venv
fi

python3 -m venv venv
print_success "Virtual environment created"

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
print_info "Upgrading pip..."
pip install --upgrade pip -q
print_success "pip upgraded"

# Install dependencies
print_info "Installing dependencies..."
pip install -r requirements.txt -q

if [ $? -eq 0 ]; then
    print_success "All dependencies installed successfully"
else
    print_error "Failed to install dependencies"
    exit 1
fi

# Create .env file if not exists
print_info "Setting up environment variables..."
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        print_success "Created .env file from template"
        print_warning "Please edit .env file with your actual values!"
    else
        print_error ".env.example not found"
        exit 1
    fi
else
    print_info ".env file already exists. Skipping..."
fi

# Create required directories
print_info "Creating required directories..."
mkdir -p logs
mkdir -p data
print_success "Directories created"

# Check if Git is initialized
if [ ! -d ".git" ]; then
    print_info "Initializing Git repository..."
    git init
    print_success "Git repository initialized"
else
    print_info "Git repository already exists"
fi

# Create .gitignore entry for .env if not exists
if ! grep -q "^\.env$" .gitignore 2>/dev/null; then
    echo ".env" >> .gitignore
    print_info "Added .env to .gitignore"
fi

echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗"
echo "║                    Setup Complete!                           ║"
echo "╚════════════════════════════════════════════════════════════╝${NC}"
echo ""
print_info "Next steps:"
echo "  1. Edit .env file with your API keys and wallet"
echo "  2. Run: source venv/bin/activate"
echo "  3. Run: python src/main.py"
echo ""
print_info "For quick start:"
echo "  make run"
echo ""
print_warning "Never share your .env file or private keys!"
