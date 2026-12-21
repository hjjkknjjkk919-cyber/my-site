#!/bin/sh
# PreToolUse(Bash): финальный рендер / GitHub Actions — только по одноразовому флагу от фразы пользователя (observation 0003).
in=$(cat); flag="$CLAUDE_PROJECT_DIR/.claude/render-approved"
if printf '%s' "$in" | grep -Eq 'gh workflow run|gh api[^"]*actions/workflows/[^"]*/dispatches|npx remotion render|remotion render'; then
  if [ -f "$flag" ]; then rm -f "$flag"; exit 0; fi
  echo "Заблокировано: финальный рендер и GitHub Actions — только после сообщения пользователя «ДА, ЗАПУСКАЙ ФИНАЛЬНЫЙ РЕНДЕР» (CLAUDE.md, правило 4)." >&2
  exit 2
fi
exit 0
