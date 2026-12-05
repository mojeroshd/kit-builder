# Pinned runtime definition for the sandbox bootstrap

`package.json` and `package-lock.json` in this directory are the
pinned Node runtime definition that `scripts/bootstrap_sandbox.py`
installs into every fresh sandbox (Remotion + the fontsource
packages the render stack resolves).

Until 2026-12-05 the bootstrap read these two files from a Studio
checkout, which made the retired Studio repository a live setup
dependency. They are vendored here instead, byte-for-byte from the
Studio checkout they were previously read from:

- `package.json` sha256:
  `66cf5a3f892452fc4c4c7e5070b702dce12ac5eabd2d7da6f3b44e395e6c9afd`
- `package-lock.json` sha256:
  `933e8c84eae11ab8ab4d9d938131b5cedf7b94f02d67468c75eef40df25a7099`

The pair stays in a directory holding only these files (plus this
note) so the lockfile discipline recorded for render projects —
generate and consume the lock beside its manifest only — holds for
the bootstrap too. The package name inside the manifest is
unchanged: `npm ci` behaviour must stay identical to the route it
replaces.
