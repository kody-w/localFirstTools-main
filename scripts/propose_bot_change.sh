#!/bin/bash
# Turn the staged changes of a workflow into a pull request; main is never pushed to.
#   propose_bot_change.sh waiting BRANCH           exit 0 when BRANCH has an open pull request that can still be merged
#   propose_bot_change.sh propose BRANCH MESSAGE   commit, replace BRANCH, open or reuse its pull request
#   propose_bot_change.sh check BRANCH             start the required checks on its open pull request, if there is one
# Needs GH_TOKEN. Run from a checkout of current main.
set -euo pipefail
command=$1 branch=$2
case "$branch" in bot/*) ;; *) echo "expected a bot/ branch, not $branch" >&2; exit 2 ;; esac

if [ "$command" = waiting ]; then
  number=$(gh pr list --base main --head "$branch" --state open --json number,mergeable \
    --jq '[.[] | select(.mergeable != "CONFLICTING")][0].number // empty')
  [ -n "$number" ] || exit 1
  echo "Pull request #$number is still waiting: merge or close it and the next run makes a new proposal."
  exit 0
fi
if [ "$command" = check ]; then
  # A pull request made with GITHUB_TOKEN starts no checks by itself.
  read -r number base head < <(gh pr list --base main --head "$branch" --state open --json number,baseRefOid,headRefOid \
    --jq '.[0] // empty | "\(.number) \(.baseRefOid) \(.headRefOid)"') || { echo "No open pull request"; exit 0; }
  for check in moonshot-gate.yml agent-fair-release-attestation.yml; do
    gh workflow run "$check" --ref main -f pr_number="$number" -f base_sha="$base" -f head_sha="$head" -f head_ref="$branch"
  done
  exit 0
fi
[ "$command" = propose ] || { echo "unknown command $command" >&2; exit 2; }

message=$3
if git diff --cached --quiet; then
  echo "No changes to propose"
  exit 0
fi
git commit -qm "$message"
git fetch -q --depth=1 origin "+refs/heads/$branch:refs/remotes/origin/$branch" || true
git push --force-with-lease origin "HEAD:refs/heads/$branch"
number=$(gh pr list --base main --head "$branch" --state open --json number --jq '.[0].number // empty')
body="Automated proposal from $GITHUB_WORKFLOW ($GITHUB_SERVER_URL/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID). Merge it to publish, or close it to discard."
if [ -n "$number" ]; then
  gh pr edit "$number" --title "$message" --body "$body"
else
  gh pr create --base main --head "$branch" --title "$message" --body "$body"
fi
