#!/bin/bash

# 🤖 RAG System API Testing Script
# Run this script to test the API endpoints

echo "====================================================================="
echo "         RAG Document QA System - API Testing Script"
echo "====================================================================="
echo ""

# Configuration
API_URL="http://localhost:8000"
TIMEOUT=30

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# ===== Helper Functions =====

test_endpoint() {
    local method=$1
    local endpoint=$2
    local data=$3
    local description=$4
    
    echo -e "${BLUE}→ Testing: ${description}${NC}"
    
    if [ "$method" = "GET" ]; then
        response=$(curl -s -X GET \
            --connect-timeout $TIMEOUT \
            "$API_URL$endpoint" \
            -H "Content-Type: application/json")
    else
        response=$(curl -s -X POST \
            --connect-timeout $TIMEOUT \
            "$API_URL$endpoint" \
            -H "Content-Type: application/json" \
            -d "$data")
    fi
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ Success${NC}"
        echo "$response" | python -m json.tool 2>/dev/null || echo "$response"
    else
        echo -e "${RED}❌ Failed${NC}"
    fi
    
    echo ""
}

# ===== Start Testing =====

echo -e "${BLUE}Checking if API is running at ${API_URL}...${NC}"
echo ""

# Test 1: Health Check
echo -e "${BLUE}[1/4] Health Check${NC}"
test_endpoint "GET" "/health" "" "Health check"

# Test 2: Root Endpoint
echo -e "${BLUE}[2/4] Root Endpoint${NC}"
test_endpoint "GET" "/" "" "Root endpoint (available endpoints)"

# Test 3: Upload PDF (you need a test PDF)
echo -e "${BLUE}[3/4] Upload PDF${NC}"
if [ -f "test_document.pdf" ]; then
    echo "→ Testing: Upload PDF file"
    response=$(curl -s -X POST \
        --connect-timeout $TIMEOUT \
        "$API_URL/upload" \
        -F "file=@test_document.pdf")
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ Success${NC}"
        echo "$response" | python -m json.tool 2>/dev/null || echo "$response"
    else
        echo -e "${RED}❌ Failed${NC}"
    fi
else
    echo -e "${RED}⚠️  Skipped: test_document.pdf not found${NC}"
fi
echo ""

# Test 4: Query (requires documents to be indexed)
echo -e "${BLUE}[4/4] Query Documents${NC}"
query_json='{
  "question": "What is artificial intelligence?",
  "top_k": 3
}'
test_endpoint "POST" "/query" "$query_json" "Query documents"

# Test 5: Get Statistics
echo -e "${BLUE}[5/5] System Statistics${NC}"
test_endpoint "GET" "/stats" "" "System statistics"

echo ""
echo "====================================================================="
echo "                    Testing Complete!"
echo "====================================================================="
echo ""
echo "📚 API Documentation: $API_URL/docs"
echo "🔍 Alternative Docs: $API_URL/redoc"
echo ""
