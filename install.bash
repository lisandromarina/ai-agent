#!/bin/bash

# Exit immediately if a command fails
set -e

# Colors for output
GREEN="\033[0;32m"
YELLOW="\033[1;33m"
RED="\033[0;31m"
NC="\033[0m" # No Color

echo -e "${GREEN}=== AI Agent Setup Script ===${NC}"

# 1. Check if Python is installed
if ! command -v python3 &> /dev/null
then
    echo -e "${RED}Error: Python3 is not installed. Please install it first.${NC}"
    exit 1
fi

# 2. Create virtual environment
echo -e "${YELLOW}Creating virtual environment...${NC}"
python3 -m venv venv

# 3. Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate

# 4. Upgrade pip
echo -e "${YELLOW}Upgrading pip...${NC}"
pip install --upgrade pip

# 5. Check if requirements.txt exists
if [ ! -f "requirements.txt" ]; then
    echo -e "${RED}Error: requirements.txt not found! Please create it first.${NC}"
    exit 1
fi

# 6. Install dependencies
echo -e "${YELLOW}Installing dependencies from requirements.txt...${NC}"
pip install -r requirements.txt

# 7. Check for .env file
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}.env file not found. Creating a new one...${NC}"
    cat <<EOL > .env
OPENAI_API_KEY=your_openai_api_key_here
EOL
    echo -e "${GREEN}A new .env file has been created. Please update it with your OpenAI API key.${NC}"
fi

echo -e "${GREEN}=== Installation Complete! ===${NC}"
echo -e "${GREEN}To activate your virtual environment, run:${NC}"
echo -e "${YELLOW}source venv/bin/activate${NC}"
echo -e "${GREEN}To start the FastAPI server, run:${NC}"
echo -e "${YELLOW}./run.sh${NC}"
