#!/usr/bin/env bash
# plugin-pack-25 installer for macOS / Linux / WSL. Windows: use install.ps1.
# Installs the 24 Claude Code plugins in pack.json at user scope, turns each on or off as
# pack.json says, and installs Agent Reach (default channels only, no logins).
#   install.sh            install / repair everything
#   install.sh --core     only the plugins marked "on" (skip the "off" ones)
#   install.sh --check    change nothing, report state; exit 1 if anything is missing or in the wrong state
#   install.sh --no-agent-reach
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
PACK="$HERE/pack.json"
MODE=install CORE=0 REACH=1
for a in "$@"; do
  case "$a" in
    --check) MODE=check ;;
    --core) CORE=1 ;;
    --no-agent-reach) REACH=0 ;;
    *) echo "unknown option: $a" >&2; exit 2 ;;
  esac
done

need() { command -v "$1" >/dev/null 2>&1 || { echo "MISSING: $1 ($2)"; return 1; }; }
need claude "install Claude Code first: https://code.claude.com" || exit 1
need node "Ponytail hooks run on Node; also used here to read pack.json" || exit 1
need git "marketplaces are git clones" || exit 1
command -v python3 >/dev/null || echo "note: python3 missing; hookify and security-guidance need it when turned on"

# Run plugin commands from a neutral folder so nothing lands in a project's .claude/settings.json.
cd "${TMPDIR:-/tmp}"

j() { node -e "const p=require(process.argv[1]);$2" "$PACK"; }
MARKETS=$(j x "for(const m of p.marketplaces)console.log(m.name+' '+m.source)")
PLUGINS=$(j x "for(const q of p.plugins)console.log(q.id+' '+q.state)")

have_market() { claude plugin marketplace list --json 2>/dev/null | node -e "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>process.exit(JSON.parse(s||'[]').some(m=>m.name===process.argv[1])?0:1))" "$1"; }
plugin_state() { # prints on / off / missing
  claude plugin list --json 2>/dev/null | node -e "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{const r=JSON.parse(s||'[]').filter(x=>x.id===process.argv[1]&&x.scope==='user');console.log(r.length?(r[0].enabled?'on':'off'):'missing')})" "$1"
}

FAIL=0
echo "== marketplaces"
while read -r name src; do
  if have_market "$name"; then echo "ok      $name"
  elif [ $MODE = check ]; then echo "MISSING $name ($src)"; FAIL=1
  elif claude plugin marketplace add "$src" >/dev/null 2>&1; then echo "added   $name"
  else echo "FAILED  marketplace add $src"; FAIL=1; fi
done <<< "$MARKETS"

echo "== plugins (user scope)"
while read -r id want; do
  [ $CORE = 1 ] && [ "$want" = off ] && continue
  now=$(plugin_state "$id")
  if [ $MODE = check ]; then
    if [ "$now" = "$want" ]; then printf 'ok      %-48s %s\n' "$id" "$now"
    else printf 'WRONG   %-48s %s (want %s)\n' "$id" "$now" "$want"; FAIL=1; fi
    continue
  fi
  if [ "$now" = missing ]; then
    out=$(claude plugin install "$id" --scope user --json 2>&1) || { echo "FAILED  install $id: $out" | head -3; FAIL=1; continue; }
    now=on
  fi
  if [ "$want" = on ] && [ "$now" != on ]; then claude plugin enable "$id" --scope user >/dev/null 2>&1 || FAIL=1; fi
  if [ "$want" = off ] && [ "$now" != off ]; then claude plugin disable "$id" --scope user >/dev/null 2>&1 || FAIL=1; fi
  printf '%-7s %-48s %s\n' ok "$id" "$(plugin_state "$id")"
done <<< "$PLUGINS"

# The plugin and a copied ponytail skill folder would load the same rules twice.
if [ -d "$HOME/.claude/skills/ponytail" ] && [ "$(plugin_state ponytail@ponytail)" = on ]; then
  if [ $MODE = check ]; then echo "WARN    ~/.claude/skills/ponytail duplicates the plugin"
  else mkdir -p "$HOME/.claude/skills-off" && mv "$HOME/.claude/skills/ponytail" "$HOME/.claude/skills-off/ponytail" && echo "moved   ~/.claude/skills/ponytail -> ~/.claude/skills-off/ (plugin replaces it)"; fi
fi

if [ $REACH = 1 ]; then
  echo "== agent-reach"
  add_uv_bin() { for b in "$HOME/.local/bin" "$(uv tool dir --bin 2>/dev/null)"; do [ -n "$b" ] && [ -d "$b" ] && case ":$PATH:" in *":$b:"*) ;; *) PATH="$b:$PATH" ;; esac; done; }
  add_uv_bin
  if command -v agent-reach >/dev/null 2>&1; then
    echo "ok      agent-reach $(agent-reach version 2>/dev/null | node -e "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{try{const r=JSON.parse(s);console.log(r.result&&r.result.version||'')}catch(e){console.log(s.trim())}})")"
  elif [ $MODE = check ]; then echo "MISSING agent-reach"; FAIL=1
  elif ! command -v uv >/dev/null 2>&1; then
    echo "SKIPPED agent-reach: needs uv. Install uv (https://docs.astral.sh/uv/), then rerun."; FAIL=1
  else
    SRC=$(j x "console.log(p.cli[0].source)")
    if uv tool install "$SRC" >/dev/null 2>&1 && add_uv_bin && agent-reach setup >/dev/null 2>&1; then echo "added   agent-reach (default channels: web, github, youtube, bilibili, v2ex)"
    else echo "FAILED  agent-reach install; see docs/troubleshooting.md in its repo"; FAIL=1; fi
  fi
fi

[ $MODE = install ] && echo "Restart Claude Code (quit fully, reopen) so plugins and hooks load."
exit $FAIL
