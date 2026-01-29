#!/bin/bash
# Generate OpenAPI schema from FastAPI backend and convert to TypeScript types

set -e

BACKEND_DIR="$(dirname "$0")/../backend"
FRONTEND_DIR="$(dirname "$0")/../frontend"
SCHEMA_FILE="$BACKEND_DIR/openapi.json"
TYPES_OUTPUT="$FRONTEND_DIR/src/types/generated.ts"

echo "🔄 Generating OpenAPI schema..."

# Generate OpenAPI JSON from FastAPI
cd "$BACKEND_DIR"
python -c "
import json
from app.main import app

# Get OpenAPI schema
schema = app.openapi()

# Write to file
with open('openapi.json', 'w') as f:
    json.dump(schema, f, indent=2)

print('✅ OpenAPI schema generated: openapi.json')
"

echo "🔄 Converting to TypeScript types..."

cd "$FRONTEND_DIR"

# Use openapi-typescript to generate TypeScript types
npx openapi-typescript "$SCHEMA_FILE" -o "$TYPES_OUTPUT"

echo "✅ TypeScript types generated: $TYPES_OUTPUT"
echo ""
echo "📝 Import with:"
echo "   import type { paths, components } from '@/types/generated';"
