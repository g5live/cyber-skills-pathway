# Private staging and recovery

This is a single-instance Linux staging setup with SQLite on a persistent disk. It is for a private rehearsal behind an HTTPS proxy with restricted access. Do not put it on the public internet as a production login service. A public hosted beta still needs a supported identity provider, a data migration and privacy/deletion process, abuse controls, monitoring and a named operator.

## Start the service

Install `requirements-staging.txt` in a fresh virtual environment. Run the app as an unprivileged service user. Keep the following in the service’s secrets and environment settings:

| Setting | Purpose |
| --- | --- |
| `SECRET_KEY` | Stable, high-entropy secret of at least 32 characters. Keep it outside source control. |
| `PROGRESS_DB` | Absolute path in an existing private persistent directory, for example `/srv/pathway-state/progress.sqlite3`. Keep its neighbouring `progress-learners/` directory on the same volume. |
| `PATHWAY_TRUSTED_HOSTS` | Comma-separated approved HTTP hostnames, including the HTTPS proxy hostname. |

Run `gunicorn --workers 1 --bind 127.0.0.1:8000 wsgi:app` behind the proxy. The proxy handles HTTPS and private access. Do not publish the Gunicorn port. `/healthz` checks that the worker can serve a request, not whether a backup is recoverable. Staging enables secure cookies, blocks guest learning access, disables public registration and leaves the optional tutor off. The local Python script is still the development entry point.

## Accounts and privacy

Provision learners with `flask --app wsgi create-learner USERNAME`. Provide initial credentials through a private route. After confirming the learner’s identity through an agreed channel, run `flask --app wsgi recover-learner USERNAME` to set a new password. This retains progress and revokes existing app sessions. The command prompts for the password; do not put it in the command line. There is no self-service email reset.

Signed-in learners can download their own progress and evidence under Preferences. The export contains answers and reflections but excludes credentials and other learners’ records. Keep exports private. Guest progress is not automatically assigned to a newly registered account.

Have an operator handle deletion or retention requests before inviting users. Temporarily stop the staging app, confirm account ownership, remove the account and associated records with an agreed retention process, and record when backup copies expire. A managed identity and database migration, self-service privacy controls, and this support process still need rehearsal before public launch.

## Rehearse recovery

1. Stop the app for a consistent snapshot across account and learner databases. Keep the one-time backup directory on encrypted, restricted storage.
2. Run `python backup_progress.py /srv/pathway-state/progress.sqlite3 /srv/pathway-backups/rehearsal-01`. Use a new directory for each snapshot. The command copies SQLite databases, checks them for integrity and refuses to overwrite an existing directory.
3. Restore into another new directory with `python backup_progress.py /srv/pathway-backups/rehearsal-01/progress.sqlite3 /srv/pathway-restore/rehearsal-01`.
4. Point an isolated staging worker at the restored database path. Verify login, one learner's progress and evidence, and separation from a second account. Retain the original live files until the rehearsal is approved.

Keep deployment secrets out of the database backup. A staging restore can use a new signing secret so old cookies are not carried over. Record tested Python/server versions, the test date and any remaining support work.

[Flask’s Gunicorn deployment guidance](https://flask.palletsprojects.com/en/stable/deploying/gunicorn/)
