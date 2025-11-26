#!/bin/bash

# YouTube Summarizer - Environment Setup Script
# This script creates a virtual environment and installs all dependencies

echo "🎥 YouTube Summarizer - Setup Script"
echo "===================================="
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment"
    exit 1
fi

echo "✅ Virtual environment created"
echo ""

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

if [ $? -ne 0 ]; then
    echo "❌ Failed to activate virtual environment"
    exit 1
fi

echo "✅ Virtual environment activated"
echo ""

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip --quiet

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo "✅ Dependencies installed successfully"
echo ""

# Check for .env file
if [ ! -f .env ]; then
    echo "⚠️  No .env file found"
    echo "📝 Creating .env.example template..."

    cat > .env.example << 'EOF'
# Groq API Key
# Get your free API key from: https://console.groq.com
GROQ_API_KEY=your_groq_api_key_here
EOF

    echo "✅ Created .env.example"
    echo ""
    echo "📋 Next steps:"
    echo "   1. Copy .env.example to .env:"
    echo "      cp .env.example .env"
    echo ""
    echo "   2. Edit .env and add your Groq API key"
    echo "      Get one for free at: https://console.groq.com"
    echo ""
else
    echo "✅ .env file already exists"
    echo ""
fi

echo "🎉 Setup complete!"
echo ""
echo "To run the application:"
echo "   1. Activate the virtual environment (if not already active):"
echo "      source venv/bin/activate"
echo ""
echo "   2. Make sure your .env file has GROQ_API_KEY set"
echo ""
echo "   3. Run the Streamlit app:"
echo "      streamlit run app.py"
echo ""
echo "To deactivate the virtual environment later:"
echo "   deactivate"
echo ""
