# Snowflake CLI Authentication (Key-Pair)

The `snow` CLI connection `IX53364` uses **key-pair authentication** instead of
browser-based OAuth, so `snow sql` and any automation (e.g. Airflow) can
authenticate non-interactively.

## Why

The connection originally used `authenticator = "OAUTH_AUTHORIZATION_CODE"`,
which opens a browser for every session. That doesn't work for scripted or
scheduled runs (and won't work for Airflow's Snowflake connection later
either), so it was replaced with an RSA key pair registered on the
`SOFTWAREOFCHOICE` user.

Docs: [Key-pair authentication](https://docs.snowflake.com/en/user-guide/key-pair-auth) ·
[snow CLI connection config](https://docs.snowflake.com/en/developer-guide/snowflake-cli/connecting/configure-connections)

## Setup

1. Generate an unencrypted PKCS#8 key pair:

   ```bash
   mkdir -p ~/.snowflake/keys
   openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out ~/.snowflake/keys/rsa_key.p8 -nocrypt
   openssl rsa -in ~/.snowflake/keys/rsa_key.p8 -pubout -out ~/.snowflake/keys/rsa_key.pub
   chmod 600 ~/.snowflake/keys/rsa_key.p8
   ```

2. Register the public key on the Snowflake user (run interactively — this
   still needs the old OAuth browser flow once, since the CLI isn't
   key-pair-authenticated yet at this point):

   ```bash
   snow sql -c IX53364 -q "ALTER USER SOFTWAREOFCHOICE SET RSA_PUBLIC_KEY='$(grep -v -- '-----' ~/.snowflake/keys/rsa_key.pub | tr -d '\n')';"
   ```

3. Point the connection at the private key in
   `~/.snowflake/connections.toml`:

   ```toml
   [IX53364]
   account = "eb35023.us-east-2.aws"
   user = "SOFTWAREOFCHOICE"
   authenticator = "SNOWFLAKE_JWT"
   private_key_file = "/home/kedar/.snowflake/keys/rsa_key.p8"
   ```

4. Set it as the default connection so `-c IX53364` isn't needed on every
   call:

   ```bash
   snow connection set-default IX53364
   ```

5. Verify — should return immediately with no browser prompt:

   ```bash
   snow connection test
   ```

## Key locations

| File | Purpose | Committed? |
| --- | --- | --- |
| `~/.snowflake/keys/rsa_key.p8` | Private key | Never — stays on this machine only |
| `~/.snowflake/keys/rsa_key.pub` | Public key | No (not needed once registered in Snowflake, but harmless) |
| `~/.snowflake/connections.toml` | Connection config, references the private key path | No — outside the repo |

Nothing under `~/.snowflake/` lives in this repository, so there's no
`.gitignore` entry needed for it.

## Rotating the key

Snowflake supports two active key slots (`RSA_PUBLIC_KEY` and
`RSA_PUBLIC_KEY_2`) for zero-downtime rotation: generate a new pair, set it as
`RSA_PUBLIC_KEY_2`, switch `connections.toml` to the new private key, verify,
then clear the old key with `ALTER USER SOFTWAREOFCHOICE UNSET RSA_PUBLIC_KEY`.
