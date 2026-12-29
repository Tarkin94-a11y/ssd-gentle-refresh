# Code signing policy and enrollment checklist

The v15.0.1 build is unsigned. The project has no approved SignPath identity in this build. No publisher endorsement is implied. Do not turn off Windows protections to start a blocked build.

## Responsibility and approval

[Privacy policy](PRIVACY.md) · [Component review](docs/THIRD_PARTY.md) · [Reporting a security issue](SECURITY.md)

SSD Gentle Refresh has one maintainer, [Tarkin94-a11y](https://github.com/Tarkin94-a11y), who holds all three roles.

| Role | Responsibility |
| --- | --- |
| Repository administrator and committer | Maintain the source, dependencies, packaging and build workflows. |
| Reviewer | Review every external contribution, including changes to automation, before merging. |
| Signing approver | Inspect the exact source revision, build origin, test results and artifact before manually approving each signing request. |

These responsibilities are held by the same person. There is no independent second reviewer. Multi-factor authentication is required on GitHub and on any signing account before it is used. Automation may submit eligible builds for approval but may never approve its own requests.

## Provider status

The first SignPath Foundation application was declined because the project needs broader independent adoption and visibility. We plan to reapply when there is more public evidence of both. The following attribution is reserved for use after acceptance and activation of production signing under the [Foundation terms](https://signpath.org/terms).

> Free code signing provided by [SignPath.io](https://about.signpath.io), certificate by [SignPath Foundation](https://signpath.org).

## Candidate
Only reviewed GPL-3.0-only project sources and approved dependencies belong in an artifact. Build from a reviewed commit with read-only CI permissions. Keep the report, SHA-256, component manifest and notices with the artifact. A GitHub digest establishes byte equality to the release asset. It does not identify a Windows publisher.

## Enrollment and release
1. Prepare repository ownership evidence, project description, maintainers, downstream dependency licenses, privacy policy, removal instructions, release history and build logs. Resolve the [notice checklist](docs/THIRD_PARTY.md) before applying.
2. Confirm role assignments and protect the release environment. Restrict signing to reviewed commits and exact artifacts produced by trusted CI. Do not expose keys or signing credentials to PR jobs.
3. Before enrollment is enforced, add approved leaf certificate DER SHA-256 fingerprints to SIGNERS12 in app/updater/authenticode.py. Overlap old and new pins during planned rotations. Prepare recovery instructions for expired or revoked identities.
4. Insert an approved signing service after packaging and before checksum and inventory. Timestamp the signature. Set SGR_SIGNER_SHA256 in the release validation environment. The workflow fails when it is configured and the artifact is unsigned or unexpected. It does not submit code to a service.
5. Verify the signed EXE on a clean Windows machine. Test a valid build, an unrelated signer, a changed file, an unavailable trust service, update and rollback. Recompute final asset digests and SBOM. Require human approval for publication. Never re-use a release tag.
6. For suspected compromise, suspend releases, contact the signing provider and publish a security advisory with affected hashes and recovery instructions.

## Updater
An empty pin set blocks installation via the updater. Downloads retain SHA-256 and immutable GitHub asset checks. When enrolled, Windows [Get-AuthenticodeSignature](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/get-authenticodesignature) must return Valid and the signer must match a pinned fingerprint. Failure to query Windows stops installation. This is additional verification. It cannot confer trust on an unsigned executable.
