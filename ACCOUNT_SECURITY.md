# ORCHID account setup and security

ORCHID uses one shared administrator account with a display name and local password. On first run, create a unique password from the setup screen. It is stored as a salted scrypt hash in SQLite. The account does not use email or an external identity provider. This simple shared-password approach is intended only for the loopback-only trusted workstation; do not expose the app to a network.

Passwords must be 8–128 characters and include an uppercase letter, a number, and a special character. Sign-in and local password-reset attempts are rate limited. Manage the display name and password from the profile menu's **System Settings** entry.

Account, profile, sign-in, and sign-out changes are written to the Audit Trail. Passwords are never recorded. The account is stored in the ORCHID SQLite database. Back up that database securely.

This implementation is intended for the app's current loopback-only workstation server. Sessions are held in memory and expire eight hours after the most recent authenticated API activity; restarting the server signs everyone out. Do not expose this HTTP server to a LAN or the public internet. A network deployment needs HTTPS, durable/revocable sessions, and a deployment-specific security review first.
