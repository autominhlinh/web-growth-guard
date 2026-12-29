# Publish a stable release

Use Python 3.11 or newer. The release starts when the owner publishes a stable GitHub Release. Pull requests run offline controls. **Run workflow** checks the last locked public release without requesting publishing rights.

## Before tagging

1. Prepare and test the distribution files in a clean directory outside the repository. Inspect every entry, including the bundles and their metadata. Never include credentials, session records or user inputs.
2. Use a new version in the product and all distribution filenames. Keep the file layout in `tools/publication.py` and include every file except the checksum list itself in SHA256SUMS.txt. Use lowercase SHA-256, two spaces and the filename. Run the wheel audit and tests first. Keep the release lock out of the source export to avoid a circular hash.
3. Set TAG to the new stable tag and ASSETS to that directory. Use a temporary file so a failed check leaves the old lock intact.

```sh
python tools/test_publication.py
python tools/publication.py lock "$TAG" "$ASSETS" > new-lock.json &&
  mv new-lock.json .github/release-lock.json
```

4. Review the digest changes and source together in the pull request. Keep the tested files frozen. Check that the intended main commit passed the push checks. Create a fresh tag on that exact commit and upload the same files to its draft release. Check the release before publishing it as latest. Add only this new exact tag to the existing pypi environment rules before publishing. The required reviewer must still approve the deployment.

## What happens next

The workflow checks the exact wheel, source distribution and Linux bundle. Keep the existing PyPI publisher bound to publish-pypi.yml and the protected pypi environment. The MCP publisher accepts only the locked Web Growth Guard bundle URL and digest. Only publication jobs request short-lived identities. They do not check out project code.

The owner must control write access to tags and workflow files. OIDC tokens for MCP can cover the owner namespace. Review any changes to these jobs with that in mind. A checksum confirms bytes, not that a change was safe to approve.

If a job fails, check the registry and the job summary first. Allow time for caching. Re-run **all jobs** on the same published event so the plan checks every destination again. Matching versions are skipped. A changed digest, stale tag or different main commit requires investigation. Do not replace a tag, republish a conflicting version or bypass a reviewer. Disable the workflow to pause future publication and fix forward with a new reviewed version.
