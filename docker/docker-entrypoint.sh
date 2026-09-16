#!/bin/bash
set -eu

AUTH_DIR=/claude-auth

if [ "$(id -u)" = 0 ]; then
  mkdir -p "$AUTH_DIR"
  chown agent:agent "$AUTH_DIR"
  exec gosu agent "$0" "$@"
fi

mkdir -p "$HOME/.claude"

# A persisted credential means this is not the first run: restore it and mark
# onboarding complete so Claude skips the first-run flow (theme, login, trust).
if [ -f "$AUTH_DIR/.credentials.json" ]; then
  cp "$AUTH_DIR/.credentials.json" "$HOME/.claude/.credentials.json"
  chmod 600 "$HOME/.claude/.credentials.json"
  echo '{ "hasCompletedOnboarding": true, "projects": { "/workspace": { "hasTrustDialogAccepted": true } } }' > "$HOME/.claude.json"
fi

# Save the credential whenever it changes, so a login survives any exit.
( set +e
  while true; do
    if [ -f "$HOME/.claude/.credentials.json" ] && \
       { [ ! -f "$AUTH_DIR/.credentials.json" ] || \
         [ "$HOME/.claude/.credentials.json" -nt "$AUTH_DIR/.credentials.json" ]; }; then
      tmp=$(mktemp "$AUTH_DIR/.credentials.json.tmp.XXXXXX")
      cp "$HOME/.claude/.credentials.json" "$tmp"
      chmod 600 "$tmp"
      mv -f "$tmp" "$AUTH_DIR/.credentials.json"
    fi
    sleep 5
  done ) &

git config --global --add safe.directory '*'

# A linked worktree's .git file points at a host path that means nothing here,
# so name the real admin directory through the environment instead of
# rewriting the file, which the host still needs as it is. The copy in
# ~/.git-env is what `docker exec` shells pick up, via .bashrc.
if [ -z "${GIT_DIR:-}" ] && [ -f /workspace/.git ]; then
  worktree=$(basename "$(cut -d' ' -f2 < /workspace/.git)")
  if [ -d "/repo/.git/worktrees/$worktree" ]; then
    export GIT_DIR="/repo/.git/worktrees/$worktree"
    export GIT_WORK_TREE=/workspace
cat > "$HOME/.git-env" <<GITENV
export GIT_DIR=$GIT_DIR
export GIT_WORK_TREE=$GIT_WORK_TREE
GITENV
  fi
fi

if [ -f /workspace/uv.lock ] && ! cmp -s /workspace/uv.lock "$VIRTUAL_ENV/uv.lock.stamp"; then
  echo "uv.lock changed since the image was built - syncing $VIRTUAL_ENV ..."
  uv sync --frozen --no-install-project --directory /workspace
  cp /workspace/uv.lock "$VIRTUAL_ENV/uv.lock.stamp"
fi

exec "$@"
