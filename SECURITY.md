# Security policy

## Supported versions

| Version | Supported |
|---|---|
| 1.1.x | Yes |
| < 1.1 | No |

## Reporting a vulnerability

Please **do not open a public issue** for security problems. Use GitHub's private vulnerability reporting:
open the **Security** tab of this repository and choose **Report a vulnerability**. If that option is not
available, contact the maintainers through their GitHub profiles and ask for a private channel.

Include the affected app and solution version, steps to reproduce, and the potential impact. You can expect an
acknowledgement within five working days and a status update as the report is triaged.

## Scope and data handling

This repository is intended to contain **no secrets, tenant identifiers, personal data or proprietary branding**.
CI blocks non-placeholder e-mail addresses and tenant URLs in the source trees. If you find such data in the
repository, report it as described above so it can be removed from the history, and rotate any exposed credential.

When deploying, grant the apps only the SharePoint and Microsoft 365 permissions they need and review the
security-group mappings in [`docs/CONFIGURATION.md`](docs/CONFIGURATION.md).
