# Fork notes

This repository is a fork of [Vexa-ai/vexa](https://github.com/Vexa-ai/vexa) (Apache-2.0). It exists
to run Vexa self-hosted for meetings held in Czech, Slovak, Estonian and English, and to carry
integrations that are specific to this deployment.

## Remotes and syncing

| Remote | Repository | Use |
|---|---|---|
| `origin` | this fork | day-to-day branches and pull requests |
| `upstream` | `Vexa-ai/vexa` | the official project; read-only for this fork |

```bash
git fetch upstream
git switch main && git merge upstream/main && git push origin main
```

`main` here is `upstream/main` plus a small number of fork-only commits (this file and the note at
the top of the README), so syncing is a merge. Keep other fork-only work on its own branches, so a
change that is useful to everybody can be offered upstream as a pull request without untangling it.

## Running it

Follow the upstream deployment docs: [Lite](docs/docs/deployment-lite.mdx) for a single machine,
[Compose](docs/docs/deployment.mdx) or [Kubernetes](docs/docs/deployment-kubernetes.mdx) for a
shared deployment.

Two things to set for this deployment, in the repo-root `.env`:

```bash
# Pin a release. The checkout's deploy scripts and the image must be from the same line:
# the moving `v012` tag is older than `main`, and `make lite` fails its checks against it.
IMAGE_TAG=v0.13.4-rc.2

# Restrict language detection to the languages spoken here; `cs` is the fallback.
DEFAULT_TRANSCRIPTION_LANGUAGE=cs
DEFAULT_TRANSCRIPTION_ALLOWED_LANGUAGES=cs,sk,et,en
```

## Transcription

Vexa calls an OpenAI-compatible `/v1/audio/transcriptions` endpoint
(`TRANSCRIPTION_SERVICE_URL`). For Czech, Slovak and Estonian use a `large-v3` class Whisper
model on a GPU: the unit in [`deploy/transcription`](deploy/transcription) with
`MODEL_SIZE=large-v3-turbo` (or `large-v3`). Smaller models detect these languages but transcribe
them poorly, and a `large-v3` class model on CPU does not keep up with a live meeting.
