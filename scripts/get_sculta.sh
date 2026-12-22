#!/usr/bin/env bash
# Sculta (бывшая Forma, github.com/wrong-nebula/sculta) — движок точных 3D-моделей. Скачивает закреплённую версию рядом с проектом
# и собирает из исходников (~2–3 минуты, нужен cargo). Печатает путь к программе; если уже собрана — сразу.
# Пример: S=$(bash scripts/get_sculta.sh) && "$S" eval --strict --out sims/models/tank.obj sims/models/tank.sculta
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
dir="${SCULTA_DIR:-$(dirname "$root")/wrong-nebula/sculta}"
rev=9a2e4cae299dc2794b34b282cd5c72e62dec73b4                     # версия 0.4.8-dev, код просмотрен 22.12.2026
bin="$dir/target/release/sculta"
if [ ! -x "$bin" ]; then
  [ -d "$dir/.git" ] || { mkdir -p "$dir"; git -C "$dir" init -q; git -C "$dir" remote add origin https://github.com/wrong-nebula/sculta; }
  git -C "$dir" cat-file -e "$rev^{commit}" 2>/dev/null || git -C "$dir" fetch -q --depth 1 origin "$rev"
  git -C "$dir" checkout -q "$rev"
  (cd "$dir" && cargo build --release --locked -p sculta-cli >&2)
fi
echo "$bin"
