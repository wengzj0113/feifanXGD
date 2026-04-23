#!/bin/bash
# Initialize database for Docker deployment

set -e

echo "Waiting for MySQL to be ready..."
sleep 5

# Run the database initialization script
cd /app
python -c "
import sys
sys.path.insert(0, '/app')
from app.database import engine, Base
from app.models import *

# Create all tables
Base.metadata.create_all(bind=engine)
print('Database tables created successfully')
"

# Run sample data initialization if requested
if [ "$INIT_SAMPLE_DATA" = "true" ]; then
    echo "Initializing sample data..."
    python -m app.scripts.init_db || echo "Sample data init skipped (may already exist)"
fi

echo "Database initialization complete"
