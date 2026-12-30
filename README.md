# howgood-apply

A small Python script that submits a signed job application to
[HowGood's apply API](https://howgood-apply-api.howgood.workers.dev/how-to/).

It sends your details as JSON, with an HMAC-SHA256 signature of the request body
in the `X-HMAC-Signature` header.

## Setup

You need Python 3.10 or newer. The script has no other dependencies.

```bash
git clone https://github.com/mjoynes-wombat-web/howgood-apply.git
cd howgood-apply
```

## Usage

Preview the request first. `--dry-run` prints the JSON body and signature without
sending anything:

```bash
python3 howgood_apply.py \
  --name "Your Name" \
  --email you@example.com \
  --resume https://example.com/resume.pdf \
  --location "City, Country" \
  --linkedin https://www.linkedin.com/in/your-profile \
  --code-link https://github.com/your-name/your-repo \
  --years-python 5 \
  --years-django 3 \
  --dry-run
```

To submit the application, run the same command without `--dry-run`.

### Options

| Option | Required | Description |
| --- | --- | --- |
| `--name` | yes | Full name |
| `--email` | yes | Contact email |
| `--resume` | yes | Resume URL (PDF preferred) |
| `--location` | yes | City and country |
| `--linkedin` | yes | LinkedIn profile URL |
| `--code-link` | yes | URL of the code used to apply |
| `--years-python` | no | Years of Python, as a whole number |
| `--years-django` | no | Years of Django, as a whole number |
| `--repos` | no | URL of other repos or a portfolio |
| `--notes` | no | Anything else to tell HowGood |
| `--dry-run` | no | Print the request without sending it |

### Result

The script prints the response's status code and body. A successful application
returns `201` and a timestamp:

```text
201 {"timestamp": "2026-02-03T12:00:00Z"}
```

The exit code is `0` on success, `1` if the application was rejected or no response
came back, and `2` if the options are invalid.

If no response came back, the printed error helps you decide what to do:

- **Never connected**, such as `Connection refused` or a failed host lookup: nothing
  was sent, so it is safe to try again.
- **Anything else**, such as `timed out`: the application may have arrived. The API has
  no documented way to look it up, so ask HowGood before sending it again.

## Type checking

This is optional, and only needed if you change the code. It installs
[mypy](https://mypy-lang.org/) in a local `.venv` folder and runs it in strict mode
(needs pip 25.1 or newer):

```bash
python3 -m venv .venv
.venv/bin/pip install --group dev
.venv/bin/mypy
```
