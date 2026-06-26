#!/usr/bin/env bash
# clip — save a reading note from stdin or a file
# Usage: clip [options]
#   echo "content" | clip --title "Article Title" --tags "React,Frontend"
#   clip --title "Note Title" --tags "tag1,tag2" --source "https://..."
#
# Reads the note body from stdin if no --body argument given.

set -euo pipefail

NOTES_DIR="${HOME}/.openclaw/workspace/reading-notes"
INDEX_FILE="$NOTES_DIR/index.md"

mkdir -p "$NOTES_DIR/notes"

# Ensure index exists
if [[ ! -f "$INDEX_FILE" ]]; then
  cat > "$INDEX_FILE" <<'EOF'
# 阅读笔记索引

| ID | 标题 | 标签 | 日期 |
|----|------|------|------|
EOF
fi

# Parse args
TITLE=""
TAGS=""
SOURCE=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --title)  TITLE="$2";  shift 2 ;;
    --tags)   TAGS="$2";   shift 2 ;;
    --source) SOURCE="$2"; shift 2 ;;
    *) shift ;;
  esac
done

[[ -z "$TITLE" ]] && { echo "需要 --title 参数"; exit 1; }

# Generate ID
DATE_STR=$(date +%Y%m%d)
COUNT=$(find "$NOTES_DIR/notes" -name "${DATE_STR}-*.md" 2>/dev/null | wc -l)
SEQ=$(printf "%03d" $((COUNT + 1)))
ID="${DATE_STR}-${SEQ}"
DATE=$(date +%Y-%m-%d)

# Read body from stdin
BODY=$(cat)

# Format tags as array
TAG_ARRAY="[$(echo "$TAGS" | sed 's/,/, /g')]"

# Write note file
NOTE_FILE="$NOTES_DIR/notes/$ID.md"
cat > "$NOTE_FILE" <<EOF
---
id: $ID
title: $TITLE
date: $DATE
tags: $TAG_ARRAY
source: ${SOURCE:-}
---

$BODY
EOF

# Append to index
echo "| $ID | $TITLE | $TAGS | $DATE |" >> "$INDEX_FILE"

echo "✅ 笔记已保存：$NOTE_FILE"
echo "   标题：$TITLE"
echo "   标签：$TAGS"
