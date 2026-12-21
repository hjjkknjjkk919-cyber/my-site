#!/bin/sh
# UserPromptSubmit: если в СООБЩЕНИИ пользователя есть фраза разрешения — ставим одноразовый флаг (observation 0003).
in=$(cat)
case "$in" in *"ДА, ЗАПУСКАЙ ФИНАЛЬНЫЙ РЕНДЕР"*) : > "$CLAUDE_PROJECT_DIR/.claude/render-approved" ;; esac
exit 0
