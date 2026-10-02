#!/usr/bin/env bash
set -euo pipefail

# Run this only from a fresh clone after rotating/revoking any real credentials
# that may have appeared in the affected history.
#
# This removes Emergent-generated commit-key metadata from commit messages
# without embedding any of the historical values in this script.
#
# GitHub documents history rewriting as a destructive operation. Coordinate
# collaborators, close/rebase open work, force-push all affected refs, and
# contact GitHub Support if cached sensitive objects must be purged.

git filter-repo --sensitive-data-removal \
  --message-callback 'import re; return re.sub(br"(?m)^Emergent-Commit-Key:.*$\\n?", b"", message)'

echo
echo "History rewritten locally."
echo "Review refs and verify with:"
echo "  git log --all --format=%B | grep -n 'Emergent-Commit-Key' || true"
echo "  git grep -n 'Emergent-Commit-Key' \$(git rev-list --all) || true"
echo
echo "If the removed value was a real credential, rotate/revoke it first."
echo "After verification, force-push the rewritten refs and follow GitHub's sensitive-data removal guidance."
