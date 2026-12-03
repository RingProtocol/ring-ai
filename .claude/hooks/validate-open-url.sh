#!/usr/bin/env bash
# PreToolUse hook: restrict open/xdg-open to app.ring.exchange URLs.
#
# Security finding addressed:
#   M-1: The swap/liquidity planner skills pre-approve Bash(open:*) and
#        Bash(xdg-open:*). This hook narrows that to a single quoted
#        https://app.ring.exchange URL, so a skill cannot be steered into
#        opening an arbitrary or look-alike domain.
#
# Design (fail closed):
#   1. Fast path: allow only when the WHOLE command is exactly
#        open "<url>" | open '<url>' | xdg-open "<url>" | xdg-open '<url>'
#      with one https://app.ring.exchange URL of URL-safe characters. The host
#      is anchored, so app.ring.exchange@evil.com / .evil.com / :443@evil.com
#      and http:// all fall through to the scan below.
#   2. Scan: strip quoting that can hide a command name, split the command into
#      segments on shell separators and grouping (; && || | & newline ` ( ) { }
#      $( ), and, per segment, skip leading assignments and wrappers Claude Code
#      is documented to strip (timeout, time, nice, nohup, stdbuf, command,
#      builtin, noglob, xargs) plus common exec wrappers (env, exec, sudo, ...).
#      If the first real word of any segment is open/xdg-open, block.
#   A leading run of env assignments (VAR="sh -c id" xdg-open ...) is stripped
#   first with a quote-aware pass, since those make xdg-open run $BROWSER.
#   Otherwise allow: the command does not invoke open/xdg-open.
#
# This mirrors how Claude Code itself reasons about compound commands and
# wrappers, so a command it would auto-approve under Bash(open:*) is the same
# command this hook inspects. It is defense in depth; Claude Code permission
# rules remain the primary gate. Known limitation: a shell separator or the
# literal word "open" buried inside a quoted argument (e.g. a commit message
# "...; open ...") can trip the scan and block a benign command; rephrase or
# approve it manually. We prefer that over letting an open bypass through.
set -uo pipefail

INPUT=$(cat)
TOOL_NAME=$(printf '%s' "$INPUT" | jq -r '.tool_name // empty')
COMMAND=$(printf '%s' "$INPUT" | jq -r '.tool_input.command // empty')

# Only process Bash tool calls with a command.
[ "$TOOL_NAME" = "Bash" ] || exit 0
[ -n "$COMMAND" ] || exit 0

block() {
  jq -cn --arg reason "BLOCKED: $1 Only a single quoted app.ring.exchange or app.uniswap.org HTTPS URL can be opened automatically, e.g. open \"https://app.ring.exchange/#/swap?chain=ethereum\"." \
    '{decision: "block", reason: $reason}'
  exit 0
}

# 1) Fast path: the whole command is exactly one open/xdg-open with one quoted
#    app.ring.exchange URL. The host is anchored so only "/..." or end-of-URL
#    may follow it.
# The quoted Uniswap LP query embeds JSON objects with literal braces.
URL_CHARS='[A-Za-z0-9._~:/?#&=%+,{}-]'
ALLOWED_RE="^(open|xdg-open)[[:space:]]+(\"https://app\\.(ring\\.exchange|uniswap\\.org)(/${URL_CHARS}*)?\"|'https://app\\.(ring\\.exchange|uniswap\\.org)(/${URL_CHARS}*)?')[[:space:]]*$"
if [[ $COMMAND =~ $ALLOWED_RE ]]; then
  exit 0
fi

# 2) Leading env assignments: VAR="sh -c id" xdg-open "<url>" makes xdg-open run
#    $BROWSER. Strip a run of quote-aware assignments and block if the next word
#    is open/xdg-open. (A clean command already returned via the fast path.)
LEAD_STRIPPED=$(printf '%s' "$COMMAND" | sed -E "s/^[[:space:]]*([A-Za-z_][A-Za-z0-9_]*=(\"[^\"]*\"|'[^']*'|[^[:space:]]*)[[:space:]]+)+//")
LEAD_WORD=$(printf '%s' "$LEAD_STRIPPED" | awk '{print $1}')
LEAD_WORD=$(printf '%s' "$LEAD_WORD" | tr -d '\042\047\134')
LEAD_WORD=${LEAD_WORD#\$}
LEAD_BASE=${LEAD_WORD##*/}
if [ "$LEAD_BASE" = "open" ] || [ "$LEAD_BASE" = "xdg-open" ]; then
  block "open/xdg-open with an environment assignment or extra arguments is not allowed."
fi

# 3) Scan for open/xdg-open in command position.
# 3a) Expose command names hidden by quoting: turn $IFS into a space, $'x'/$"x"
#     -> drop the $, then delete " ' and \ so "open", 'open', op""en, o\pen,
#     and open$IFS"..." all reduce to open.
NORMALIZED=$(printf '%s' "$COMMAND" | sed -E "s/[$][{]IFS[}]/ /g; s/[$]IFS/ /g; s/[$]'/'/g; s/[$]\"/\"/g" | tr -d '\042\047\134')
# 3b) Turn shell separators and grouping into newlines so each command segment
#     starts its own line. $( becomes a separator too.
NORMALIZED=$(printf '%s' "$NORMALIZED" | sed -E 's/[$][(]/\n/g; s/[;&|`(){}]/\n/g')

# Wrappers and keywords that run the following word as the real command.
is_wrapper() {
  case "$1" in
    env | command | builtin | exec | eval | nohup | time | nice | stdbuf | timeout | setsid | ionice | flock | noglob | nocorrect | sudo | doas | xargs | then | do | else | elif | fi | done)
      return 0 ;;
    *) return 1 ;;
  esac
}

found_open=0
while IFS= read -r seg; do
  rest=$seg
  while :; do
    read -r word more <<<"$rest" || true
    [ -n "$word" ] || break
    w=${word#\$}            # $'open' -> open after quote removal above
    base=${w##*/}           # /usr/bin/open -> open
    if [ "$base" = "open" ] || [ "$base" = "xdg-open" ]; then
      found_open=1
      break
    fi
    case "$w" in
      *=* | -*) rest=$more; continue ;;             # assignment or option flag
    esac
    # pure number or duration (timeout 30, nice 5, 1m) -> keep scanning
    case "$w" in
      [0-9]*) case "$w" in *[!0-9smhd.]*) ;; *) rest=$more; continue ;; esac ;;
    esac
    if is_wrapper "$w"; then
      rest=$more
      continue
    fi
    break                   # first real command word; not open
  done
  [ "$found_open" -eq 0 ] || break
done < <(printf '%s\n' "$NORMALIZED")

if [ "$found_open" -eq 1 ]; then
  block "open/xdg-open must be a single quoted app.ring.exchange URL with no other command, wrapper, or argument."
fi

exit 0
