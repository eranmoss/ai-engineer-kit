#!/usr/bin/env bash
# Installs the skills baseline into ~/.claude/skills/ as symlinks.
#
# cookbook §7 (onboarding: install the skills baseline) · status: Adopting · purpose: Example day-one installer for the skills baseline; dry run unless --install
#
# EXAMPLE ARTIFACT. It writes nothing without --install. Default is a dry run, because
# this file is read as teaching material far more often than it is run, and a reader
# trying it out must not silently acquire two skills on every project they touch.
#
# Symlinks and not copies, deliberately: a copy is a fork that nobody remembers to
# refresh, and the whole §7 argument is one source of truth per rule. The cost is that
# moving or deleting this repo breaks the links, which --list will show you.
#
# Obsolete when: the tool gains a first-class way to install a skill set from a repo.
#   ./skills/install.sh             dry run, writes nothing
#   ./skills/install.sh --install   actually create the links
#   ./skills/install.sh --list      what is installed now, and where it points
#
# CLAUDE_SKILLS_DIR overrides the destination, which is how the fixtures exercise it
# without going near a real config.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"

skills() { find "$HERE" -mindepth 2 -maxdepth 2 -name SKILL.md -printf '%h\n' | sort; }

if [ "${1:-}" = "--list" ]; then
  for src in $(skills); do
    name=$(basename "$src"); link="$DEST/$name"
    if [ ! -e "$link" ] && [ ! -L "$link" ]; then printf '   not installed  %s\n' "$name"
    elif [ ! -L "$link" ];                  then printf '   NOT A LINK     %s -> %s (a copy; it will drift)\n' "$name" "$link"
    elif [ "$(readlink -f "$link")" != "$src" ]; then printf '   POINTS ELSEWHERE %s -> %s\n' "$name" "$(readlink "$link")"
    elif [ ! -d "$link" ];                  then printf '   BROKEN LINK    %s -> %s\n' "$name" "$(readlink "$link")"
    else                                         printf '   ok             %s\n' "$name"
    fi
  done
  exit 0
fi

DRY=1
[ "${1:-}" = "--install" ] && DRY=0
if [ "$DRY" = 1 ]; then
  echo "dry run. Nothing will be written. Re-run with --install to create the links."
  echo "destination would be: $DEST"
  echo
  for src in $(skills); do echo "   would link $(basename "$src")"; done
  exit 0
fi

mkdir -p "$DEST"
for src in $(skills); do
  name=$(basename "$src"); link="$DEST/$name"
  # Refuse to replace a real directory: it is somebody's own skill, not ours to delete.
  if [ -e "$link" ] && [ ! -L "$link" ]; then
    echo "SKIP $name: $link exists and is not a link. Move it aside if you want ours." >&2
    continue
  fi
  ln -sfn "$src" "$link"
  echo "installed $name"
done
echo
echo "verify with: $0 --list"
