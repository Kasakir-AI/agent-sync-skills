---
name: pinned-tag
description: Pin GitHub Actions and reusable workflows to verified commits. Use when replacing a mutable ref, addressing an unpinned dependency alert, or updating an existing SHA pin.
---

# Pin GitHub Actions to commits

1. Inspect `uses:` entries in workflows and composite action metadata. Identify the intended upstream repository, path, and release. Preserve the subdirectory or reusable workflow path. A local `uses: ./...` reference follows the calling repository's revision. Container references use image digests.
2. Resolve the intended tag against the canonical upstream. For a pin-only change, preserve the intended version. If a rolling tag moved and the task requires preserving previously executed code, recover the commit from trusted run records or an existing dependency lockfile rather than guessing.
3. Verify that the object is a commit and that the pinned tree contains the expected action metadata or workflow file. Review upstream changes when updating an existing pin.

## Resolve an exact tag

With `repo` set to the canonical HTTPS or SSH URL and `tag` to the exact intended tag, run this in a POSIX shell. It fetches only the named tag into an isolated bare repository and peels annotated tags to a commit.

```sh
(
    set -eu
    : "${repo:?Set the canonical upstream URL}" "${tag:?Set the release tag}"
    git check-ref-format "refs/tags/$tag"
    scratch=$(mktemp -d)
    trap 'rm -rf -- "$scratch"' EXIT
    git init --bare --quiet "$scratch"
    git -C "$scratch" fetch --quiet --depth=1 --no-tags -- "$repo" "refs/tags/$tag"
    git -C "$scratch" rev-parse --verify 'FETCH_HEAD^{commit}'
)
```

Use the full 40-character commit SHA for a GitHub Actions pin. A fetch failure or a tag that resolves to a tree or blob leaves the dependency unresolved. For a read-only preview, use `git ls-remote --exit-code --tags "$repo" "refs/tags/$tag" "refs/tags/$tag^{}"`. Match the ref column exactly, prefer the peeled row when present, and verify the object type separately. Sorting these rows can sort by SHA first. The `--refs` option hides peeled rows. Use the configured credential helper or SSH identity for private upstreams.

## Apply and verify

- Replace only the ref after `@` and record the verified release in a YAML comment. For example, the shape for a reusable workflow is `uses: owner/repo/.github/workflows/build.yml@FULL_COMMIT_SHA # vX.Y.Z`. Keep the SHA and comment in sync on updates.
- Follow the repository's dependency lockfile workflow where available. A direct pin controls that reference. Inspect nested `uses:` and runtime downloads for remaining mutable dependencies.
- Run the repository's workflow linter if available and check the patch for unintended changes to runner requirements, inputs, permissions, and secrets. Verify the affected workflow through its normal CI path.

[GitHub Actions secure use reference](https://docs.github.com/en/actions/reference/security/secure-use)
