# :gear: Glodrik Platform Ansible Collection

**Configure Glodrik as code.**

`glodrik.platform` has modules for everything you set up in [Glodrik](https://github.com/glodrik-forge/glodrik), and a
role that configures it from YAML files. Keep projects, inventories, templates and schedules in Git, for the whole
organization or in each team's own repository.

Everything goes by name, not by ID. A second run changes nothing, check mode and `--diff` show what would change, and
an existing configuration can be exported.

**Requirements:** `ansible-core` 2.16 or later and a personal API token of Glodrik. There are no additional Python
packages or Ansible collections to install.

## :wrench: Install

Install it from [Ansible Galaxy](https://galaxy.ansible.com/ui/repo/published/glodrik/platform/):

```sh
ansible-galaxy collection install glodrik.platform
```

Or add it to your `requirements.yml` and run `ansible-galaxy collection install -r requirements.yml`:

```yaml
collections:
  - name: glodrik.platform
```

## :rocket: Configure a team from its repository

1. Make a token in Glodrik, under your user menu, and set where to find Glodrik. The token can do what its user can: an
   admin of the team is enough for a team's configuration.

   ```sh
   export GLODRIK_URL=https://glodrik.example.com
   export GLODRIK_TOKEN=...
   ```

2. Put the configuration into a directory. How many files there are and what they're called is up to you.

   ```yaml
   # glodrik_config/project.yml
   projects:
     - name: Linux playbooks
       url: https://git.example.com/linux/playbooks.git
       credential: Git
   credentials:
     - name: Git
       kind: scm
       username: glodrik
       password: "{{ vault_git_token }}"
   ```

   ```yaml
   # glodrik_config/patching.yml
   defaults:
     templates:
       project: Linux playbooks
       inventory: Linux servers
       folder: Patching
   templates:
     - name: Update servers
       playbook: patching/update.yml
       limit: all
     - name: Restart servers
       playbook: patching/restart.yml
       limit: web
   schedules:
     - name: Every Sunday
       template: Patching/Update servers
       timezone: Europe/Vienna
       rule:
         frequency: weeks
         weekdays: [sun]
         times: ["03:00"]
   ```

3. Run the role.

   ```yaml
   # configure_glodrik.yml
   - name: Configure Glodrik
     hosts: localhost
     gather_facts: false
     roles:
       - role: glodrik.platform.glodrik_configuration
         vars:
           glodrik_configuration_organization: Platform
           glodrik_configuration_team: Linux
           glodrik_configuration_directories:
             - glodrik_config
   ```

   ```sh
   ansible-playbook configure_glodrik.yml --check --diff
   ansible-playbook configure_glodrik.yml
   ```

## :open_file_folder: Configuration files

A file has a list for each kind of object. The entries have the options of the kind's module:

| List | Module | | List | Module |
| --- | --- | --- | --- | --- |
| `organizations` | `organization` | | `projects` | `project` |
| `teams` | `team` | | `inventories` | `inventory` |
| `users` | `user` | | `inventory_hosts` | `inventory_host` |
| `user_groups` | `user_group` | | `inventory_groups` | `inventory_group` |
| `grants` | `grant` | | `inventory_sources` | `inventory_source` |
| `credentials` | `credential` | | `folders` | `folder` |
| `execution_environments` | `execution_environment` | | `templates` | `template` |
| `gateways` | `gateway` | | `schedules` | `schedule` |
| `namespaces` | `library_namespace` | | `notifiers` | `notifier` |
| `remote_sources` | `library_remote_source` | | `notification_subscriptions` | `notification_subscription` |
| `library_files` | `library_publish` | | `zones` | `zone` |

`settings` has the options of the module `settings`, for the whole installation; `zones` belong to it too. The same lists can be role variables
with the prefix `glodrik_configuration_`, such as `glodrik_configuration_templates`.

- **Owner.** Entries belong to the role's organization and team. An entry with `team: ""` belongs to the organization,
  and it can name another `organization` or `team`.
- **Defaults.** `defaults` sets options for all entries of a kind in the same file.
- **Variables.** Ansible evaluates templates in the files, and reads values encrypted with Ansible Vault. Mark a value
  that a playbook should evaluate later, such as in a host's variables, as `!unsafe`.
- **Names of others.** An object that an entry names is looked up in the team first, then in the organization, then
  among what other teams have. If two teams have one of that name, give its ID.
- **Left out and empty.** What an entry leaves out stays as it is in Glodrik. An empty text or list clears it.
- **Renames.** `new_name` renames an object and `new_team` moves it. They can stay until the name itself is changed.

### Remove objects

`state: absent` in an entry removes the object. To remove whatever isn't in the files, name the kinds:

```yaml
glodrik_configuration_remove_unlisted:
  - templates
  - schedules
```

With `glodrik_configuration_team`, only that team's objects are compared. Look at `--check` first.

### Secrets

Glodrik never returns a secret, so Ansible can't tell whether it's the same one. Tasks with secrets set them each time
and report a change. With `glodrik_configuration_update_secrets: false`, they are only set where there is none yet.

### Parts of the configuration

Each kind has a tag: `ansible-playbook configure_glodrik.yml --tags templates,schedules`. The tags are `settings`,
`organizations`, `users`, `zones`, `credentials`, `execution_environments`, `gateways`, `notifiers`, `defaults` (of organizations
and teams), `library`, `remote_sources`, `projects`, `inventories`, `templates`, `schedules`,
`notification_subscriptions`, `grants` and `remove`.

All variables are in the
[role's documentation](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/README.md).

## :package: Modules

`ansible-doc glodrik.platform.<name>` shows the options of each.

| Modules | For |
| --- | --- |
| `organization`, `team`, `user`, `user_group`, `grant` | Who there is, and what they may do |
| `credential`, `execution_environment`, `gateway` | What jobs run with |
| `project`, `sync` | Projects and their syncs |
| `inventory`, `inventory_host`, `inventory_group`, `inventory_source` | Inventories |
| `folder`, `template`, `schedule` | Templates and their schedules |
| `webhook_secret` | Webhooks that sync projects or launch templates |
| `job_launch`, `job_wait`, `job_cancel` | Jobs |
| `notifier`, `notification_subscription` | Notifications |
| `library_namespace`, `library_publish`, `library_collection`, `library_remote_source` | The Library |
| `settings`, `worker`, `zone`, `api_token`, `report_token` | The installation and tokens |
| `object_info`, `export` | What there is |

The lookup `glodrik.platform.api` returns the answer to any GET request of the API.

The connection's options can be set once for all modules:

```yaml
- name: Update the web servers
  hosts: localhost
  gather_facts: false
  module_defaults:
    group/glodrik.platform.glodrik:
      glodrik_url: https://glodrik.example.com
      glodrik_token: "{{ vault_glodrik_token }}"
  tasks:
    - name: Update and wait
      glodrik.platform.job_launch:
        organization: Platform
        team: Linux
        template: Patching/Update servers
        limit: web
        wait: true
```

For a new Glodrik without a token, `api_token` makes one with the user name and password of the administrator.

## :outbox_tray: Export

`export` returns the configuration of an organization or a team as the role reads it. It names the secrets, which you
have to add. The filter `config_yaml` writes it as YAML with `!unsafe` in front of text with templates, such as
`{{ inventory_hostname }}` in a host's variables, so that Ansible leaves them alone when the role reads the files.

```yaml
- name: Export the team
  glodrik.platform.export:
    organization: Platform
    team: Linux
  register: glodrik_export

- name: Write the files
  ansible.builtin.copy:
    content: "{{ {item.key: item.value} | glodrik.platform.config_yaml }}"
    dest: "glodrik_config/{{ item.key }}.yml"
    mode: "0644"
  loop: "{{ glodrik_export.config | dict2items }}"
  loop_control:
    label: "{{ item.key }}"
```

## :truck: Move from AWX or Ansible Automation Platform

| AWX or Ansible Automation Platform | Glodrik |
| --- | --- |
| Organization, team, user | `organizations`, `teams`, `users`. Roles go to groups: `user_groups` and `grants` |
| Credential | `credentials`. Own credential types become the kind `environment`, with variables and files |
| Hub repositories and remotes | `namespaces`, `library_files` and `remote_sources` |
| Instance groups and hop nodes for other networks | `gateways`, or `zones` where only the other network may connect to Glodrik |
| Project | `projects` |
| Inventory, host, group, inventory source | `inventories`, `inventory_hosts`, `inventory_groups`, `inventory_sources` |
| Job template | `templates` of a team, in folders instead of labels |
| Survey | `survey`, converted by the filter `glodrik.platform.from_aap_survey` |
| Schedule | `schedules`, with its rrule converted by the filter `glodrik.platform.from_rrule` |
| Notification template | `notifiers` and `notification_subscriptions` |

Glodrik has no workflow templates.

The filters take what `ansible.controller` takes, so existing variables can be used:

```yaml
templates:
  - name: Create a VM
    project: Linux playbooks
    playbook: vm/create.yml
    inventory: Linux servers
    limit: hypervisors
    survey: "{{ create_vm_survey | glodrik.platform.from_aap_survey }}"
schedules:
  - name: First Sunday
    template: Patching/Update servers
    timezone: "{{ (first_sunday | glodrik.platform.from_rrule).timezone }}"
    rule: "{{ (first_sunday | glodrik.platform.from_rrule).rule }}"
```

## :robot: AI attribution

[AIA Primarily AI, New content, Human-initiated, Reviewed, Claude Opus 5.5 v1.0](https://aiattribution.github.io/)

This collection is written with AI. Human authors decide what is built, and review and approve every change.

## :handshake: Contributing and license

Use the [issue chooser](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/issues/new/choose) to ask a
question or report a problem. See
[Contributing](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/CONTRIBUTING.md) to make
changes and [Security](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/SECURITY.md) for
private vulnerability reporting.

This collection is licensed under the
[GNU General Public License v3.0 or later](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/LICENSE).
