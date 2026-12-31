# Release Slate

Report GitHub, the Claude Directory and any personal installation separately. For a Planner release, finish when Claude shows the intended version and a fresh public install loads the released skill. If review or propagation is pending, record the version people can still install and the next check.

## Verify and publish the source

1. Choose the components in scope. Run the [repository checks and behavior trials](BUILD_PLAN.md), preserve unrelated edits and record the tested tree. For native Slate, check both manifests, the package version, a fresh install, an upgrade and [rollback](PLUGINS.md#switch-versions). Slate Web has its own version.
2. For Planner, bump the version for each new release, run [build and verification](planner/README.md#build-and-verify) and [behavior checks](planner/README.md#behavior-checks). Keep the previous public install in a disposable profile for an upgrade trial.
3. Verify the merged tree matches the tested tree. Publish the approved annotated tags on that commit. Native Slate uses `vX.Y.Z` as the latest GitHub release. Planner uses `planner-vX.Y.Z` with its two ZIPs and `SHA256SUMS`. Keep published tags and assets immutable. On retry, check their targets and hashes and resume at the missing step.

## Publish to the Claude Directory

Use the full source checkout for the intended version. The directory reads only `planner/plugin` from the tracked Git ref. The publisher portal stores documentation, support and policy links separately. The [directory builder](planner/directory.py) keeps the skill, license and icon byte-identical to the Claude ZIP, with privacy, support and usage text in the bundle.

### Prepare the directory tag

Run from the repository root with GitHub CLI, Python 3.11+ and Claude Code. Read **Serving** in the publisher's **Versions** tab and match its commit to the previous tag. Preserve `name`, `displayName` and the full `author` field, including its URL. Use a new packaging tag for each submission that needs changed files. The example reproduces the 0.7.0 directory revision from the previous 0.6.0 listing.

```sh
set -eu
version=0.7.0
release="planner-v$version"
tag="$release-r3"
previous=planner-v0.6.0-r2
work=$(mktemp -d)
stage="$work/source"
archive="$work/slate-planner-claude-$version.zip"
gh release download "$release" --repo kingsframe/slate --dir "$work"
(cd "$work" && sha256sum -c SHA256SUMS)
python3 -B planner/package.py
cmp "$work/SHA256SUMS" planner/dist/SHA256SUMS
git fetch origin "refs/tags/$previous:refs/tags/$previous"
git rev-parse "$previous^{commit}"
python3 -B -m planner.directory "$archive" "$stage" --live-tag "$previous"
claude plugin validate "$stage/planner/plugin" --profile directory --strict
```

Review the generated files. Only the seven Planner files belong in the distribution tree. For an **existing tag**, compare it with the staged tree and skip creation. A difference needs investigation.

```sh
git fetch origin "refs/tags/$tag:refs/tags/$tag"
mkdir "$work/tagged"
git archive "$tag" | tar -x -C "$work/tagged"
diff -r "$stage" "$work/tagged"
git rev-parse "$tag^{commit}"
```

For a **new tag only**, publish the distribution as its own snapshot. Keep the source branch and ZIP release intact. Record the source commit and archive digest.

```sh
source_commit=$(git rev-parse "$release^{commit}")
git -C "$stage" init -b directory
git -C "$stage" add -- planner/plugin
git -C "$stage" diff --cached --check
git -C "$stage" commit -m "Package Planner $version for Claude from $source_commit"
git -C "$stage" tag -a "$tag" -m "Claude Directory from $release ($source_commit)" -m "$(cd "$work" && sha256sum "slate-planner-claude-$version.zip")"
git -C "$stage" push git@github.com:kingsframe/slate.git "refs/tags/$tag:refs/tags/$tag"
git -C "$stage" rev-parse "$tag^{commit}"
```

### Update the existing listing

1. Open [Submissions](https://claude.ai/directory/manage) → **Slate Feature Planner**. Check **Overview** and **Versions** first. If the intended commit is live, go straight to verification. If it is scanning or in review, follow that submission. Changing the ref can cancel a pending publish request.
2. Confirm the listing's privacy, documentation and support links. Under **Settings → Source**, verify `kingsframe/slate` and `planner/plugin`. Set **Tracked branch or tag** to the exact directory tag and save. Leave the publication mode unchanged.
3. In **Versions**, compare the new commit with the tag. Check both security and directory policy. If refused, read **Review**, fix the finding and validate a fresh revision before re-submitting. Preserve the last working version. See [Anthropic's update instructions](https://claude.com/docs/plugins/submit#update-a-published-plugin).
4. With automatic publishing off, select **Publish update** on the row for the passing commit. Verify **Live now** and **Serving**. An older approved version can still have a publish button. Leave it alone.

### Verify what users receive

Open the [public listing](https://claude.ai/plugins/id/96eddd7c-a564-4f16-869d-0cda55b927c1%40anthropic-plugin-directory). Check **Version** and the **Source** commit, then run the network check with the downloaded ZIP.

```sh
python3 -B -m planner.check_clients --directory-zip "$archive"
```

This installs `slate-feature-planner@anthropic-plugin-directory` in an empty profile, checks the version and all generated files, and discovers `/slate-planner:plan-feature` without sending a prompt. Compare any commit suffix with the directory tag. The default client checks use a local catalog and cannot establish public availability.

If the portal shows the new version but users still get the old one, record the observed versions and retry the public checks. The portal advises allowing up to an hour for propagation. Refresh an existing profile with `claude plugin marketplace update anthropic-plugin-directory`. A delay alone is no reason to submit or publish again.

In the previous disposable profile, run `claude plugin update slate-feature-planner@anthropic-plugin-directory` and check `claude plugin list`. Open a fresh chat for a [revision trial](planner/README.md#behavior-checks) when testing behavior. Record the installed source, version, checks and gaps. Keep one Planner copy enabled per profile. For a temporary fallback, use the [previous verified ZIP](planner/README.md#install-a-personal-copy). A local switch leaves the public listing unchanged.
