# AGENTS.md: the glodrik.platform collection

Rules for anyone, human or agent, changing this collection. What it does is in [`README.md`](README.md), how to
contribute in [`CONTRIBUTING.md`](CONTRIBUTING.md).

## How it's built

- `plugins/module_utils/client.py` speaks to Glodrik's API. `kinds.py` has the tables: the kinds of objects, which
  option is which API field, and what identifies an entry of a configuration. `module.py` finds objects by name and
  makes them as wanted; `export.py` is the way back. The modules only add what's special about their object.
- The role `glodrik_configuration` reads its variables and directories through `plugins/lookup/config.py`, then calls
  one module per entry. Its tasks are in the order in which objects need each other: what a team shares is shared
  before others use it, and removal goes the other way.

## Rules

- Standard library and what ansible-core brings only, with every ansible-core `meta/runtime.yml` allows.
- Modules take names, not IDs, and a second run changes nothing. They support check mode, also for objects that an
  earlier task would make, and diff mode with names.
- Secrets never go into results, diffs or error messages.
- An option that isn't set leaves Glodrik's value alone; an empty one clears it.
- A new field in Glodrik's API (`api/src/glodrik_api/schemas.py` in the glodrik repository) needs: the module's option
  and its documentation, `FIELDS` in `kinds.py`, the export, the role's task, and `tests/system/files/everything.yml`.
- Role: no comments in tasks, no blocks but for `rescue`; a `# title:`, `# required:` and `# description:` above each
  variable. `README.md` and `meta/argument_specs.yml` are generated, see `CONTRIBUTING.md`.
- New files start with the same copyright and license lines as the others (GPL-3.0-or-later). A change users notice
  gets a fragment in `changelogs/fragments/`; `CHANGELOG.md` is generated, don't edit it.
- `galaxy.yml`'s `version` changes only through the release workflow.

## Checks

```sh
python3 -m venv /tmp/platform-lint && /tmp/platform-lint/bin/pip install --require-hashes -r requirements-lint.txt
PATH=/tmp/platform-lint/bin:$PATH
ruff check . && ruff format --check . && yamllint . && ansible-lint && reuse lint && antsibull-changelog lint
python3 .github/scripts/role_docs.py check
```

`ansible-lint` needs the collection on `ANSIBLE_COLLECTIONS_PATH`, at `ansible_collections/glodrik/platform`. There,
`ansible-test sanity` and `ansible-test units` run too, and `tests/system/run.sh` against a Glodrik for tests.
