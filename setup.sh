#!/usr/bin/env bash
# setup.sh – One-command setup for Copilot Agent on GitHub Codespaces
set -e

echo "🚀 Setting up Copilot Agent..."

# Install Python dependencies
pip install -e . --quiet

echo ""
echo "✅ Installation complete!"
echo ""
echo "📋 Quick Start:"
echo "   1. Set your token:"
echo "      export GITHUB_TOKEN=your_token_here"
echo "      # or: export COPILOT_TOKEN=your_token"
echo "      # or: export OPENAI_API_KEY=your_key"
echo ""
echo "   2. Run the agent:"
echo "      copilot-agent"
echo ""
echo "   3. Or run a single query:"
echo "      copilot-agent 'list files in the current directory'"
echo ""
echo "   4. Or run as a module:"
echo "      python -m agent"
echo ""
