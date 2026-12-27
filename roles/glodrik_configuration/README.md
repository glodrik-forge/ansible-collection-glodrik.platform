<!-- DOCSIBLE START -->


# 📃 Role documentation - glodrik_configuration

Brief documentation of role **glodrik_configuration**.



Configures Glodrik as code, from variables and from files in git repositories


| Role information                | Value           |
|--------------------- |-----------------|
| Last dev update      | 2026-12-27 |
| Last release         | 2026-12-14 |
| README update        | 2026-12-27 |
| Version              | 1.1.0 |
| Category             | Ansible |
| Sub category         | Configuration |
| Git Repository       | https://github.com/glodrik-forge/ansible-collection-glodrik.platform |




<details>
<summary><b>🧩 Argument Specifications in meta/argument_specs</b></summary>

### Key: main 
**Description**: ['Configures Glodrik as code, from variables and from files in git repositories']


  - **glodrik_configuration_url**
    - **Required**: False
    - **Type**: str
    - **Default**: none
    - **Description**: Glodrik's address
  
  
  

  - **glodrik_configuration_token**
    - **Required**: False
    - **Type**: str
    - **Default**: none
    - **Description**: Personal API token of the user who configures Glodrik
  
  
  

  - **glodrik_configuration_validate_certs**
    - **Required**: False
    - **Type**: bool
    - **Default**: none
    - **Description**: Check Glodrik's TLS certificate
  
  
  

  - **glodrik_configuration_ca_path**
    - **Required**: False
    - **Type**: str
    - **Default**: none
    - **Description**: PEM file with the CA certificates to trust besides the system's
  
  
  

  - **glodrik_configuration_timeout**
    - **Required**: False
    - **Type**: int
    - **Default**: none
    - **Description**: Seconds to wait for an answer of Glodrik
  
  
  

  - **glodrik_configuration_no_log**
    - **Required**: False
    - **Type**: bool
    - **Default**: none
    - **Description**: Hide the output of tasks with secrets
  
  
  

  - **glodrik_configuration_organization**
    - **Required**: True
    - **Type**: str
    - **Default**: none
    - **Description**: Organization of everything that names no other
  
  
  

  - **glodrik_configuration_team**
    - **Required**: False
    - **Type**: str
    - **Default**: none
    - **Description**: Team of everything that names no other
  
  
  

  - **glodrik_configuration_directories**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Directories with configuration files
  
  
  

  - **glodrik_configuration_update_secrets**
    - **Required**: False
    - **Type**: bool
    - **Default**: none
    - **Description**: Set secrets again that are set already
  
  
  

  - **glodrik_configuration_sync**
    - **Required**: False
    - **Type**: bool
    - **Default**: none
    - **Description**: Sync new projects, inventory sources and remote sources
  
  
  

  - **glodrik_configuration_remove_unlisted**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Kinds of objects to remove if they aren't in the configuration
  
  
  

  - **glodrik_configuration_settings**
    - **Required**: False
    - **Type**: dict
    - **Default**: none
    - **Description**: Settings of the whole installation
  
  
  

  - **glodrik_configuration_organizations**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Organizations to manage
  
  
  

  - **glodrik_configuration_teams**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Teams to manage
  
  
  

  - **glodrik_configuration_users**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Users to manage
  
  
  

  - **glodrik_configuration_zones**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Worker zones to manage
  
  
  

  - **glodrik_configuration_user_groups**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Groups of users to manage
  
  
  

  - **glodrik_configuration_credentials**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Credentials to manage
  
  
  

  - **glodrik_configuration_execution_environments**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Execution environments to manage
  
  
  

  - **glodrik_configuration_gateways**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Gateways to manage
  
  
  

  - **glodrik_configuration_notifiers**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Notifiers to manage
  
  
  

  - **glodrik_configuration_namespaces**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Namespaces of the Library to manage
  
  
  

  - **glodrik_configuration_library_files**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Tarballs of collections and roles to publish in the Library
  
  
  

  - **glodrik_configuration_remote_sources**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Remote sources of the Library to manage
  
  
  

  - **glodrik_configuration_projects**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Projects to manage
  
  
  

  - **glodrik_configuration_inventories**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Inventories to manage
  
  
  

  - **glodrik_configuration_inventory_hosts**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Hosts of inventories to manage
  
  
  

  - **glodrik_configuration_inventory_groups**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Groups of inventories to manage
  
  
  

  - **glodrik_configuration_inventory_sources**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Sources of inventories to manage
  
  
  

  - **glodrik_configuration_folders**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Folders for templates to manage
  
  
  

  - **glodrik_configuration_templates**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Templates to manage
  
  
  

  - **glodrik_configuration_schedules**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Schedules to manage
  
  
  

  - **glodrik_configuration_webhook_secrets**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Webhook secrets of projects and templates to manage
  
  
  

  - **glodrik_configuration_notification_subscriptions**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: What notifiers notify about
  
  
  

  - **glodrik_configuration_grants**
    - **Required**: False
    - **Type**: list
    - **Default**: none
    - **Description**: Roles of users and groups, and what teams share
  
  
  

  - **glodrik_configuration_lists**
    - **Required**: False
    - **Type**: dict
    - **Default**: none
    - **Description**: The variables' values, as the files in the directories have them
  
  
  



</details>


## Requirements


None.

## Role Variables

Description of all variables.

### Defaults

Available variables are listed below, along with default values.

**Variables in defaults/main.yml can be overriden on host and group base!**



#### File: defaults/main.yml

| Variable     | Required     | Type       | Default        | Choices    | Comments       |
|--------------|--------------|-------------|-------------|-------------|-------------|
| [glodrik_configuration_url](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L8)   |  false  | str   | `{{ lookup('ansible.builtin.env', 'GLODRIK_URL') }}`  | `None`  |  Glodrik's address |
| [glodrik_configuration_token](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L13)   |  false  | str   | `{{ lookup('ansible.builtin.env', 'GLODRIK_TOKEN') }}`  | `None`  |  Personal API token of the user who configures Glodrik |
| [glodrik_configuration_validate_certs](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L17)   |  false  | bool   | `True`  | `None`  |  Check Glodrik's TLS certificate |
| [glodrik_configuration_ca_path](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L21)   |  false  | str   | ``  | `None`  |  PEM file with the CA certificates to trust besides the system's |
| [glodrik_configuration_timeout](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L25)   |  false  | int   | `30`  | `None`  |  Seconds to wait for an answer of Glodrik |
| [glodrik_configuration_no_log](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L29)   |  false  | bool   | `True`  | `None`  |  Hide the output of tasks with secrets |
| [glodrik_configuration_organization](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L34)   |  true  | str   | ``  | `None`  |  Organization of everything that names no other |
| [glodrik_configuration_team](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L39)   |  false  | str   | ``  | `None`  |  Team of everything that names no other |
| [glodrik_configuration_directories](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L45)   |  false  | list   | `[]`  | `None`  |  Directories with configuration files |
| [glodrik_configuration_update_secrets](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L51)   |  false  | bool   | `True`  | `None`  |  Set secrets again that are set already |
| [glodrik_configuration_sync](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L56)   |  false  | bool   | `True`  | `None`  |  Sync new projects, inventory sources and remote sources |
| [glodrik_configuration_remove_unlisted](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L62)   |  false  | list   | `[]`  | `None`  |  Kinds of objects to remove if they aren't in the configuration |
| [glodrik_configuration_settings](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L67)   |  false  | dict   | `{}`  | `None`  |  Settings of the whole installation |
| [glodrik_configuration_organizations](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L72)   |  false  | list   | `[]`  | `None`  |  Organizations to manage |
| [glodrik_configuration_teams](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L77)   |  false  | list   | `[]`  | `None`  |  Teams to manage |
| [glodrik_configuration_users](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L82)   |  false  | list   | `[]`  | `None`  |  Users to manage |
| [glodrik_configuration_zones](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L87)   |  false  | list   | `[]`  | `None`  |  Worker zones to manage |
| [glodrik_configuration_user_groups](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L92)   |  false  | list   | `[]`  | `None`  |  Groups of users to manage |
| [glodrik_configuration_credentials](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L97)   |  false  | list   | `[]`  | `None`  |  Credentials to manage |
| [glodrik_configuration_execution_environments](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L102)   |  false  | list   | `[]`  | `None`  |  Execution environments to manage |
| [glodrik_configuration_gateways](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L107)   |  false  | list   | `[]`  | `None`  |  Gateways to manage |
| [glodrik_configuration_notifiers](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L112)   |  false  | list   | `[]`  | `None`  |  Notifiers to manage |
| [glodrik_configuration_namespaces](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L117)   |  false  | list   | `[]`  | `None`  |  Namespaces of the Library to manage |
| [glodrik_configuration_library_files](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L122)   |  false  | list   | `[]`  | `None`  |  Tarballs of collections and roles to publish in the Library |
| [glodrik_configuration_remote_sources](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L127)   |  false  | list   | `[]`  | `None`  |  Remote sources of the Library to manage |
| [glodrik_configuration_projects](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L132)   |  false  | list   | `[]`  | `None`  |  Projects to manage |
| [glodrik_configuration_inventories](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L137)   |  false  | list   | `[]`  | `None`  |  Inventories to manage |
| [glodrik_configuration_inventory_hosts](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L144)   |  false  | list   | `[]`  | `None`  |  Hosts of inventories to manage |
| [glodrik_configuration_inventory_groups](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L149)   |  false  | list   | `[]`  | `None`  |  Groups of inventories to manage |
| [glodrik_configuration_inventory_sources](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L154)   |  false  | list   | `[]`  | `None`  |  Sources of inventories to manage |
| [glodrik_configuration_folders](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L159)   |  false  | list   | `[]`  | `None`  |  Folders for templates to manage |
| [glodrik_configuration_templates](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L164)   |  false  | list   | `[]`  | `None`  |  Templates to manage |
| [glodrik_configuration_schedules](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L169)   |  false  | list   | `[]`  | `None`  |  Schedules to manage |
| [glodrik_configuration_webhook_secrets](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L176)   |  false  | list   | `[]`  | `None`  |  Webhook secrets of projects and templates to manage |
| [glodrik_configuration_notification_subscriptions](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L181)   |  false  | list   | `[]`  | `None`  |  What notifiers notify about |
| [glodrik_configuration_grants](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/defaults/main.yml#L186)   |  false  | list   | `[]`  | `None`  |  Roles of users and groups, and what teams share |
<details>
<summary><b>🖇️ Full descriptions for vars in defaults/main.yml</b></summary>
<br>
<b>glodrik_configuration_url:</b> Such as https://glodrik.example.com. Defaults to the GLODRIK_URL environment variable.
<br>
<b>glodrik_configuration_token:</b> Defaults to the GLODRIK_TOKEN environment variable.
<br>
<b>glodrik_configuration_validate_certs:</b> None
<br>
<b>glodrik_configuration_ca_path:</b> None
<br>
<b>glodrik_configuration_timeout:</b> None
<br>
<b>glodrik_configuration_no_log:</b> None
<br>
<b>glodrik_configuration_organization:</b> Entries may have an organization of their own.
<br>
<b>glodrik_configuration_team:</b> For a team's own repository. An entry with an empty team belongs to the organization.
<br>
<b>glodrik_configuration_directories:</b> All YAML files in them and below them are read. Relative paths are searched for next to the
<br>
<b>glodrik_configuration_update_secrets:</b> Glodrik never returns secrets, so tasks with a secret always report a change. With false, secrets
<br>
<b>glodrik_configuration_sync:</b> Projects need their first sync before templates can run.
<br>
<b>glodrik_configuration_remove_unlisted:</b> Such as templates and schedules. Compares with everything the team has, or without a team the whole
<br>
<b>glodrik_configuration_settings:</b> The options of the module settings.
<br>
<b>glodrik_configuration_organizations:</b> The options of the module organization.
<br>
<b>glodrik_configuration_teams:</b> The options of the module team.
<br>
<b>glodrik_configuration_users:</b> The options of the module user.
<br>
<b>glodrik_configuration_zones:</b> The options of the module zone. They belong to the whole installation.
<br>
<b>glodrik_configuration_user_groups:</b> The options of the module user_group.
<br>
<b>glodrik_configuration_credentials:</b> The options of the module credential.
<br>
<b>glodrik_configuration_execution_environments:</b> The options of the module execution_environment.
<br>
<b>glodrik_configuration_gateways:</b> The options of the module gateway. Members and gateways others are reached through come first.
<br>
<b>glodrik_configuration_notifiers:</b> The options of the module notifier.
<br>
<b>glodrik_configuration_namespaces:</b> The options of the module library_namespace.
<br>
<b>glodrik_configuration_library_files:</b> The options of the module library_publish.
<br>
<b>glodrik_configuration_remote_sources:</b> The options of the module library_remote_source.
<br>
<b>glodrik_configuration_projects:</b> The options of the module project.
<br>
<b>glodrik_configuration_inventories:</b> The options of the module inventory.
<br>
<b>glodrik_configuration_inventory_hosts:</b> The options of the module inventory_host. Glodrik shows a host request token only once: the tokens
<br>
<b>glodrik_configuration_inventory_groups:</b> The options of the module inventory_group. Child groups come before their parents.
<br>
<b>glodrik_configuration_inventory_sources:</b> The options of the module inventory_source.
<br>
<b>glodrik_configuration_folders:</b> The options of the module folder. Folders of templates are created without being listed.
<br>
<b>glodrik_configuration_templates:</b> The options of the module template.
<br>
<b>glodrik_configuration_schedules:</b> The options of the module schedule.
<br>
<b>glodrik_configuration_webhook_secrets:</b> The options of the module webhook_secret. Glodrik makes the secret and shows it only once: the
<br>
<b>glodrik_configuration_notification_subscriptions:</b> The options of the module notification_subscription.
<br>
<b>glodrik_configuration_grants:</b> The options of the module grant.
<br>
<br>
</details>


### Vars

Available variables are listed below, along with default values.

**Variables in vars/*.yml can not be overriden on host and group base!**



#### File: vars/main.yml

| Variable     | Required     | Type       | Default        | Choices    | Comments       |
|--------------|--------------|-------------|-------------|-------------|-------------|
| [glodrik_configuration_lists](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L7)   |  false  | dict   | `{}`  | `None`  |  The variables' values, as the files in the directories have them |
| [glodrik_configuration_lists.settings](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L8)   |  None  | str   | `{{ glodrik_configuration_settings }}`  | `None`  |  None |
| [glodrik_configuration_lists.organizations](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L9)   |  None  | str   | `{{ glodrik_configuration_organizations }}`  | `None`  |  None |
| [glodrik_configuration_lists.users](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L10)   |  None  | str   | `{{ glodrik_configuration_users }}`  | `None`  |  None |
| [glodrik_configuration_lists.zones](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L11)   |  None  | str   | `{{ glodrik_configuration_zones }}`  | `None`  |  None |
| [glodrik_configuration_lists.teams](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L12)   |  None  | str   | `{{ glodrik_configuration_teams }}`  | `None`  |  None |
| [glodrik_configuration_lists.user_groups](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L13)   |  None  | str   | `{{ glodrik_configuration_user_groups }}`  | `None`  |  None |
| [glodrik_configuration_lists.credentials](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L14)   |  None  | str   | `{{ glodrik_configuration_credentials }}`  | `None`  |  None |
| [glodrik_configuration_lists.execution_environments](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L15)   |  None  | str   | `{{ glodrik_configuration_execution_environments }}`  | `None`  |  None |
| [glodrik_configuration_lists.gateways](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L16)   |  None  | str   | `{{ glodrik_configuration_gateways }}`  | `None`  |  None |
| [glodrik_configuration_lists.notifiers](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L17)   |  None  | str   | `{{ glodrik_configuration_notifiers }}`  | `None`  |  None |
| [glodrik_configuration_lists.namespaces](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L18)   |  None  | str   | `{{ glodrik_configuration_namespaces }}`  | `None`  |  None |
| [glodrik_configuration_lists.library_files](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L19)   |  None  | str   | `{{ glodrik_configuration_library_files }}`  | `None`  |  None |
| [glodrik_configuration_lists.remote_sources](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L20)   |  None  | str   | `{{ glodrik_configuration_remote_sources }}`  | `None`  |  None |
| [glodrik_configuration_lists.projects](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L21)   |  None  | str   | `{{ glodrik_configuration_projects }}`  | `None`  |  None |
| [glodrik_configuration_lists.inventories](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L22)   |  None  | str   | `{{ glodrik_configuration_inventories }}`  | `None`  |  None |
| [glodrik_configuration_lists.inventory_hosts](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L23)   |  None  | str   | `{{ glodrik_configuration_inventory_hosts }}`  | `None`  |  None |
| [glodrik_configuration_lists.inventory_groups](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L24)   |  None  | str   | `{{ glodrik_configuration_inventory_groups }}`  | `None`  |  None |
| [glodrik_configuration_lists.inventory_sources](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L25)   |  None  | str   | `{{ glodrik_configuration_inventory_sources }}`  | `None`  |  None |
| [glodrik_configuration_lists.folders](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L26)   |  None  | str   | `{{ glodrik_configuration_folders }}`  | `None`  |  None |
| [glodrik_configuration_lists.templates](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L27)   |  None  | str   | `{{ glodrik_configuration_templates }}`  | `None`  |  None |
| [glodrik_configuration_lists.schedules](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L28)   |  None  | str   | `{{ glodrik_configuration_schedules }}`  | `None`  |  None |
| [glodrik_configuration_lists.webhook_secrets](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L29)   |  None  | str   | `{{ glodrik_configuration_webhook_secrets }}`  | `None`  |  None |
| [glodrik_configuration_lists.notification_subscriptions](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L30)   |  None  | str   | `{{ glodrik_configuration_notification_subscriptions }}`  | `None`  |  None |
| [glodrik_configuration_lists.grants](https://github.com/glodrik-forge/ansible-collection-glodrik.platform/blob/main/roles/glodrik_configuration/vars/main.yml#L31)   |  None  | str   | `{{ glodrik_configuration_grants }}`  | `None`  |  None |
<details>
<summary><b>🖇️ Full Descriptions for vars in vars/main.yml</b></summary>
<br>
<b>glodrik_configuration_lists:</b> None
<br>
<b>glodrik_configuration_lists.settings:</b> None
<br>
<b>glodrik_configuration_lists.organizations:</b> None
<br>
<b>glodrik_configuration_lists.users:</b> None
<br>
<b>glodrik_configuration_lists.zones:</b> None
<br>
<b>glodrik_configuration_lists.teams:</b> None
<br>
<b>glodrik_configuration_lists.user_groups:</b> None
<br>
<b>glodrik_configuration_lists.credentials:</b> None
<br>
<b>glodrik_configuration_lists.execution_environments:</b> None
<br>
<b>glodrik_configuration_lists.gateways:</b> None
<br>
<b>glodrik_configuration_lists.notifiers:</b> None
<br>
<b>glodrik_configuration_lists.namespaces:</b> None
<br>
<b>glodrik_configuration_lists.library_files:</b> None
<br>
<b>glodrik_configuration_lists.remote_sources:</b> None
<br>
<b>glodrik_configuration_lists.projects:</b> None
<br>
<b>glodrik_configuration_lists.inventories:</b> None
<br>
<b>glodrik_configuration_lists.inventory_hosts:</b> None
<br>
<b>glodrik_configuration_lists.inventory_groups:</b> None
<br>
<b>glodrik_configuration_lists.inventory_sources:</b> None
<br>
<b>glodrik_configuration_lists.folders:</b> None
<br>
<b>glodrik_configuration_lists.templates:</b> None
<br>
<b>glodrik_configuration_lists.schedules:</b> None
<br>
<b>glodrik_configuration_lists.webhook_secrets:</b> None
<br>
<b>glodrik_configuration_lists.notification_subscriptions:</b> None
<br>
<b>glodrik_configuration_lists.grants:</b> None
<br>
<br>
</details>


## Tasks

Description of all tasks and used modules.


#### File: tasks/credentials.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Create credentials | glodrik.platform.credential | False |

#### File: tasks/defaults.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Set defaults of organizations | glodrik.platform.organization | False |
| Set defaults of teams | glodrik.platform.team | False |

#### File: tasks/execution_environments.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Create execution environments | glodrik.platform.execution_environment | False |

#### File: tasks/gateways.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Create gateways | glodrik.platform.gateway | False |

#### File: tasks/grants.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Grant roles and share | glodrik.platform.grant | False |

#### File: tasks/inventories.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Create inventories | glodrik.platform.inventory | False |
| Create hosts | glodrik.platform.inventory_host | False |
| Start the list of new host request tokens | ansible.builtin.set_fact | False |
| Collect the new host request tokens | ansible.builtin.set_fact | True |
| Create groups of hosts | glodrik.platform.inventory_group | False |
| Create inventory sources | glodrik.platform.inventory_source | False |
| Sync new inventory sources | glodrik.platform.sync | True |

#### File: tasks/library.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Create namespaces of the Library | glodrik.platform.library_namespace | False |
| Publish collections and roles | glodrik.platform.library_publish | False |

#### File: tasks/main.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Read the configuration | ansible.builtin.set_fact | False |
| Include tasks for settings | ansible.builtin.include_tasks | False |
| Include tasks for organizations and teams | ansible.builtin.include_tasks | False |
| Include tasks for users and groups | ansible.builtin.include_tasks | False |
| Include tasks for worker zones | ansible.builtin.include_tasks | False |
| Include tasks for credentials | ansible.builtin.include_tasks | False |
| Include tasks for roles on credentials | ansible.builtin.include_tasks | False |
| Include tasks for execution environments | ansible.builtin.include_tasks | False |
| Include tasks for roles on execution environments | ansible.builtin.include_tasks | False |
| Include tasks for gateways | ansible.builtin.include_tasks | False |
| Include tasks for roles on gateways | ansible.builtin.include_tasks | False |
| Include tasks for notifiers | ansible.builtin.include_tasks | False |
| Include tasks for defaults of organizations and teams | ansible.builtin.include_tasks | False |
| Include tasks for the Library | ansible.builtin.include_tasks | False |
| Include tasks for roles on namespaces of the Library | ansible.builtin.include_tasks | False |
| Include tasks for remote sources of the Library | ansible.builtin.include_tasks | False |
| Include tasks for projects | ansible.builtin.include_tasks | False |
| Include tasks for roles on projects | ansible.builtin.include_tasks | False |
| Include tasks for remote sources of the Library with a project | ansible.builtin.include_tasks | False |
| Include tasks for inventories | ansible.builtin.include_tasks | False |
| Include tasks for roles on inventories | ansible.builtin.include_tasks | False |
| Include tasks for templates | ansible.builtin.include_tasks | False |
| Include tasks for schedules | ansible.builtin.include_tasks | False |
| Include tasks for webhook secrets | ansible.builtin.include_tasks | False |
| Include tasks for notification subscriptions | ansible.builtin.include_tasks | False |
| Include tasks for roles on organizations, teams, folders and templates | ansible.builtin.include_tasks | False |
| Include tasks for removal | ansible.builtin.include_tasks | False |

#### File: tasks/notification_subscriptions.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Attach notifiers | glodrik.platform.notification_subscription | False |

#### File: tasks/notifiers.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Create notifiers | glodrik.platform.notifier | False |

#### File: tasks/organizations.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Create organizations | glodrik.platform.organization | False |
| Create teams | glodrik.platform.team | False |

#### File: tasks/projects.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Create projects | glodrik.platform.project | False |
| Sync new projects | glodrik.platform.sync | True |

#### File: tasks/remote_sources.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Create remote sources of the Library | glodrik.platform.library_remote_source | False |
| Sync new remote sources of the Library | glodrik.platform.sync | True |

#### File: tasks/remove.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Read what exists | glodrik.platform.export | True |
| Collect what to remove | ansible.builtin.set_fact | False |
| Remove webhook secrets | glodrik.platform.webhook_secret | False |
| Remove notification subscriptions | glodrik.platform.notification_subscription | False |
| Remove schedules | glodrik.platform.schedule | False |
| Remove templates | glodrik.platform.template | False |
| Remove folders | glodrik.platform.folder | False |
| Remove inventory sources | glodrik.platform.inventory_source | False |
| Remove groups of hosts | glodrik.platform.inventory_group | False |
| Remove hosts | glodrik.platform.inventory_host | False |
| Remove inventories | glodrik.platform.inventory | False |
| Remove remote sources of the Library | glodrik.platform.library_remote_source | False |
| Remove projects | glodrik.platform.project | False |
| Remove namespaces of the Library | glodrik.platform.library_namespace | False |
| Remove notifiers | glodrik.platform.notifier | False |
| Remove gateways | glodrik.platform.gateway | False |
| Remove execution environments | glodrik.platform.execution_environment | False |
| Remove grants | glodrik.platform.grant | False |
| Remove credentials | glodrik.platform.credential | False |
| Remove groups of users | glodrik.platform.user_group | False |
| Remove worker zones | glodrik.platform.zone | False |
| Remove users | glodrik.platform.user | False |
| Remove teams | glodrik.platform.team | False |
| Remove organizations | glodrik.platform.organization | False |

#### File: tasks/schedules.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Create schedules | glodrik.platform.schedule | False |

#### File: tasks/settings.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Configure settings | glodrik.platform.settings | True |

#### File: tasks/templates.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Create folders | glodrik.platform.folder | False |
| Create the folders of templates | glodrik.platform.folder | False |
| Create templates | glodrik.platform.template | False |

#### File: tasks/users.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Create users | glodrik.platform.user | False |
| Create groups of users | glodrik.platform.user_group | False |

#### File: tasks/webhook_secrets.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Create webhook secrets | glodrik.platform.webhook_secret | False |
| Start the list of new webhook secrets | ansible.builtin.set_fact | False |
| Collect the new webhook secrets | ansible.builtin.set_fact | True |

#### File: tasks/zones.yml

| Name | Module | Has Conditions |
| ---- | ------ | --------- |
| Create worker zones | glodrik.platform.zone | False |







## Dependencies

This role requires the following other roles (see meta/defaults.yml):

None.
## Author Information
René Koch

#### License

GPL-3.0-or-later

#### Minimum Ansible Version

2.16

#### Platforms

- **EL**:
  - all

<!-- DOCSIBLE END -->
