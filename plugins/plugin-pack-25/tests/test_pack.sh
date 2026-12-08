#!/usr/bin/env bash
# End-to-end test of plugin-pack-25 in a throwaway home: clean install, check, drift repair, idempotent rerun,
# hook smoke tests, and pack.json <-> installer parity. Needs claude, node, git; uv for the Agent Reach part.
#   bash tests/test_pack.sh            full test (network: GitHub)
#   bash tests/test_pack.sh --no-reach skip Agent Reach
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
S="$ROOT/skills/plugin-pack-25/scripts"
REACH=""; [ "${1:-}" = "--no-reach" ] && REACH="--no-agent-reach"
T=$(mktemp -d); export HOME="$T" CLAUDE_CONFIG_DIR="$T/.claude" UV_TOOL_DIR="$T/uv" UV_TOOL_BIN_DIR="$T/bin"
export PATH="$T/bin:$PATH"; mkdir -p "$CLAUDE_CONFIG_DIR"
pass=0; fail=0
ok()  { echo "PASS $1"; pass=$((pass+1)); }
bad() { echo "FAIL $1"; fail=$((fail+1)); }

# 2. clean install
bash "$S/install.sh" $REACH > "$T/install.log" 2>&1 && ok "clean install" || { bad "clean install"; tail -20 "$T/install.log"; }
n_on=$(node -e "console.log(require('$S/pack.json').plugins.filter(p=>p.state==='on').length)")
n_all=$(node -e "console.log(require('$S/pack.json').plugins.length)")
got=$(cd /tmp && claude plugin list --json | node -e "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{const r=JSON.parse(s);console.log(r.length+' '+r.filter(x=>x.enabled).length)})")
[ "$got" = "$n_all $n_on" ] && ok "installed $n_all, enabled $n_on" || bad "installed/enabled = $got, want $n_all $n_on"
for m in $(node -e "for(const m of require('$S/pack.json').marketplaces)console.log(m.name)"); do
  f="$CLAUDE_CONFIG_DIR/plugins/marketplaces/$m/.claude-plugin/marketplace.json"
  for id in $(node -e "for(const p of require('$S/pack.json').plugins)if(p.id.endsWith('@$m'))console.log(p.id.split('@')[0])"); do
    node -e "process.exit(require('$f').plugins.some(p=>p.name==='$id')?0:1)" || bad "$id not in $m catalogue"
  done
done; ok "all ids exist in their marketplace catalogues"

# 3. check mode is clean, then catches drift, then a rerun repairs it
bash "$S/install.sh" --check $REACH >/dev/null 2>&1 && ok "--check clean" || bad "--check after install"
(cd /tmp && claude plugin disable unslop@heydamir --scope user >/dev/null 2>&1 && claude plugin enable hookify@claude-plugins-official --scope user >/dev/null 2>&1)
bash "$S/install.sh" --check $REACH >/dev/null 2>&1 && bad "--check missed drift" || ok "--check reports drift"
bash "$S/install.sh" $REACH >/dev/null 2>&1; bash "$S/install.sh" --check $REACH >/dev/null 2>&1 && ok "rerun repairs drift" || bad "rerun did not repair"

# 4. nothing written into the folder the installer was started from
mkdir -p "$T/proj" && (cd "$T/proj" && bash "$S/install.sh" $REACH >/dev/null 2>&1); [ ! -e "$T/proj/.claude" ] && ok "no project settings written" || bad "wrote $T/proj/.claude"

# 5. duplicate ponytail skill folder gets moved aside
mkdir -p "$CLAUDE_CONFIG_DIR/skills/ponytail" && echo x > "$CLAUDE_CONFIG_DIR/skills/ponytail/SKILL.md"
bash "$S/install.sh" $REACH >/dev/null 2>&1
[ ! -e "$HOME/.claude/skills/ponytail" ] && [ -e "$HOME/.claude/skills-off/ponytail/SKILL.md" ] && ok "ponytail skill copy moved to skills-off" || bad "ponytail duplicate not moved"

# 6. hooks of the always-on plugins run and inject their rules
paths=$(cd /tmp && claude plugin list --json | node -e "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{for(const x of JSON.parse(s))console.log(x.id+' '+x.installPath)})")
PT=$(echo "$paths" | awk '/^ponytail@/{print $2}'); SP=$(echo "$paths" | awk '/^superpowers@/{print $2}')
echo '{"hook_event_name":"SessionStart","source":"startup","cwd":"/tmp"}' | CLAUDE_PLUGIN_ROOT="$PT" node -e "require(require('path').join(process.env.CLAUDE_PLUGIN_ROOT,'hooks/ponytail-activate.js'))" | grep -q "PONYTAIL MODE ACTIVE" && ok "ponytail SessionStart hook" || bad "ponytail hook"
echo '{"hook_event_name":"SessionStart","source":"startup"}' | CLAUDE_PLUGIN_ROOT="$SP" bash "$SP/hooks/session-start" | grep -q "using-superpowers" && ok "superpowers SessionStart hook" || bad "superpowers hook"

# 7. Agent Reach
if [ -z "$REACH" ]; then
  agent-reach version | grep -q '"ok": true' && ok "agent-reach runs" || bad "agent-reach version"
  [ -e "$HOME/.claude/skills/agent-reach/SKILL.md" ] && ok "agent-reach skill linked for Claude Code" || bad "agent-reach skill not linked"
  agent-reach doctor | node -e "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{const r=JSON.parse(s);const d=r.result.channels.filter(c=>c.level==='default'&&c.status==='not_added');process.exit(r.ok&&!d.length?0:1)})" && ok "agent-reach default channels added" || bad "agent-reach doctor"
fi

# 8. the two installers list the same switches and read the same pack.json
grep -q "pack.json" "$S/install.ps1" && grep -q -- "-Check" "$S/install.ps1" && grep -q -- "-Core" "$S/install.ps1" && grep -q -- "--scope user" "$S/install.ps1" && ok "install.ps1 parity" || bad "install.ps1 parity"

echo "== $pass passed, $fail failed (home: $T)"
[ $fail = 0 ]
