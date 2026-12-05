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

`main` here is `upstream/main` plus a small number of fork-only commits (listed under
[What this fork changes](#what-this-fork-changes)), so syncing is a merge. Keep other fork-only work on its own branches, so a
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

## What this fork changes

| Change | Where | In the published images? |
|---|---|---|
| Fork note and this file | `README.md`, `FORK.md` | not applicable |
| `VEXA_BOT_NAME_TEMPLATE`: the default name of a person's meeting bot, made from their own name | admin-api (`admin_api/app/bot_name.py`), wired through Compose, Helm and Lite | no |

The published `vexaai/*` images are built from upstream and do not carry the admin-api change. A
deployment that wants it builds the admin-api image from this fork's `main` (`build:` is already
declared for it in [`deploy/compose/docker-compose.yml`](deploy/compose/docker-compose.yml)) and
keeps the other images on the pinned release.

```bash
# every person's bot joins as "<their name> - zapisovatel"; a name a person set themselves wins
VEXA_BOT_NAME_TEMPLATE={name} - zapisovatel
```

## Collecting every meeting in one place

Each person signs in for themselves and sees their own meetings. Separately, the deployment's
operator webhook reports every finished meeting to a small service that files the transcript and
notes as a Markdown page in a git repository. That service is its own repository
(`vexa-collector`); on the Vexa side it needs only:

```bash
VEXA_SYSTEM_WEBHOOK_URL=http://<collector host>:8099/hook
VEXA_SYSTEM_WEBHOOK_SECRET=<openssl rand -hex 32>
VEXA_SYSTEM_WEBHOOK_ALLOW_PRIVATE_HTTP=true     # plain HTTP, private address only
```

The collector holds the admin token, so it runs inside the same private network as Vexa.
