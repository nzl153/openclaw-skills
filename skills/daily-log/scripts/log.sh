#!/usr/bin/env bash
# daily-log helper — log-done / log-wip / log-blocked / log-report / log-weekly
# Usage: log <subcommand> [text]

set -euo pipefail

LOG_DIR="${HOME}/.openclaw/workspace/daily-log"
mkdir -p "$LOG_DIR"

TODAY=$(date +%Y-%m-%d)
NOW=$(date +%H:%M)
LOG_FILE="$LOG_DIR/$TODAY.md"

# Ensure today's file exists with header
init_today() {
  if [[ ! -f "$LOG_FILE" ]]; then
    cat > "$LOG_FILE" <<EOF
# $TODAY

## 完成

## 进行中

## 阻塞

## 备注

EOF
  fi
}

# Append a line under a given section header
append_to_section() {
  local section="$1"
  local entry="$2"
  local file="$LOG_FILE"

  # Insert after the section header line
  awk -v section="## $section" -v entry="$entry" '
    $0 == section { print; print entry; next }
    { print }
  ' "$file" > "${file}.tmp" && mv "${file}.tmp" "$file"
}

cmd="${1:-help}"
shift || true
text="${*:-}"

case "$cmd" in
  done)
    init_today
    append_to_section "完成" "- [$NOW] $text"
    echo "✅ 已记录：[$NOW] $text"
    ;;

  wip)
    init_today
    append_to_section "进行中" "- $text"
    echo "🔄 已记录进行中：$text"
    ;;

  blocked)
    init_today
    append_to_section "阻塞" "- $text"
    echo "⚠️ 已记录阻塞：$text"
    ;;

  note)
    init_today
    append_to_section "备注" "- $text"
    echo "📝 已记录备注：$text"
    ;;

  report)
    # Print today's log formatted as a standup report
    if [[ ! -f "$LOG_FILE" ]]; then
      echo "今天还没有记录。先用 log done/wip/blocked 记一些吧。"
      exit 0
    fi
    echo "【日报 $TODAY】"
    echo ""
    awk '
      /^## 完成/    { section="done"; next }
      /^## 进行中/  { section="wip"; next }
      /^## 阻塞/    { section="block"; next }
      /^## 备注/    { section="note"; next }
      /^## /        { section="other"; next }
      /^# /         { next }
      /^$/          { next }
      section=="done"  { sub(/^- /, ""); print "✅ " $0 }
      section=="wip"   { sub(/^- /, ""); print "🔄 " $0 }
      section=="block" { sub(/^- /, ""); print "⚠️ " $0 }
      section=="note"  { sub(/^- /, ""); print "📝 " $0 }
    ' "$LOG_FILE"
    ;;

  weekly)
    # Summarize this week's logs
    echo "【周报】"
    echo ""
    for f in $(find "$LOG_DIR" -name "*.md" | sort | tail -7); do
      date_str=$(basename "$f" .md)
      echo "### $date_str"
      awk '
        /^## 完成/ { section="done"; next }
        /^## /     { section="other"; next }
        /^# /      { next }
        section=="done" && /^- / { sub(/^- /, "  • "); print }
      ' "$f"
      echo ""
    done
    ;;

  show)
    target="${text:-$TODAY}"
    file="$LOG_DIR/$target.md"
    if [[ -f "$file" ]]; then
      cat "$file"
    else
      echo "找不到 $target 的记录。"
    fi
    ;;

  *)
    echo "用法:"
    echo "  log done    <已完成的事>"
    echo "  log wip     <进行中的事>"
    echo "  log blocked <阻塞的事>"
    echo "  log note    <备注>"
    echo "  log report            # 生成今日日报"
    echo "  log weekly            # 生成本周周报"
    echo "  log show [YYYY-MM-DD] # 查看某天记录"
    ;;
esac
