
#!/bin/bash

PROJECT_DIR="/opt/docflow-engine"
LOG_DIR="$PROJECT_DIR/logs"

cd "$PROJECT_DIR" || exit 1

mkdir -p "$LOG_DIR"

# Prevent overlapping job executions
exec 9>"$LOG_DIR/job.lock"
flock -n 9 || exit 1

LOG_FILE="$LOG_DIR/last-run.log"

echo "Started at: $(date -Is)" > "$LOG_FILE"

docker run --rm \
    --env-file "$PROJECT_DIR/.env" \
    docflow-engine:1.0 >> "$LOG_FILE" 2>&1

EXIT_CODE=$?

echo "Finished at: $(date -Is)" >> "$LOG_FILE"
echo "Exit code: $EXIT_CODE" >> "$LOG_FILE"

exit "$EXIT_CODE"
