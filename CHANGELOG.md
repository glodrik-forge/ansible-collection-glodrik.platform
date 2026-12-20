# glodrik\.platform Release Notes

**Topics**

- <a href="#v1-1-0">v1\.1\.0</a>
    - <a href="#minor-changes">Minor Changes</a>
- <a href="#v1-0-0">v1\.0\.0</a>
    - <a href="#release-summary">Release Summary</a>
    - <a href="#new-plugins">New Plugins</a>
        - <a href="#filter">Filter</a>
        - <a href="#lookup">Lookup</a>
    - <a href="#new-modules">New Modules</a>

<a id="v1-1-0"></a>
## v1\.1\.0

<a id="minor-changes"></a>
### Minor Changes

* gateway \- new options <code>kind</code> and <code>members</code> for gateway groups \(needs Glodrik 0\.2\.2 or later\)\.
* glodrik\_configuration \- gateways take <code>kind</code> and <code>members</code>\, inventories <code>gateway</code>\; the export writes them\.
* inventory \- new option <code>gateway</code>\, for hosts that get none from themselves or their groups \(needs Glodrik 0\.2\.2 or later\)\.

<a id="v1-0-0"></a>
## v1\.0\.0

<a id="release-summary"></a>
### Release Summary

The first version \- modules\, plugins and a role that configure Glodrik as code\.

<a id="new-plugins"></a>
### New Plugins

<a id="filter"></a>
#### Filter

* glodrik\.platform\.from\_aap\_survey \- Turn a survey of AWX into one for Glodrik\.
* glodrik\.platform\.from\_rrule \- Turn a schedule\'s rrule into a rule for Glodrik\.
* glodrik\.platform\.unlisted \- Find what to remove from Glodrik\.

<a id="lookup"></a>
#### Lookup

* glodrik\.platform\.api \- Read from Glodrik\'s API\.
* glodrik\.platform\.config \- Read Glodrik\'s configuration from directories\.

<a id="new-modules"></a>
### New Modules

* glodrik\.platform\.api\_token \- Manage personal API tokens\.
* glodrik\.platform\.credential \- Manage credentials\.
* glodrik\.platform\.execution\_environment \- Manage execution environments\.
* glodrik\.platform\.export \- Export the configuration of an organization or a team\.
* glodrik\.platform\.folder \- Manage folders for templates\.
* glodrik\.platform\.gateway \- Manage gateways\.
* glodrik\.platform\.grant \- Manage roles of users\, groups and teams\.
* glodrik\.platform\.inventory \- Manage inventories\.
* glodrik\.platform\.inventory\_group \- Manage groups of an inventory\.
* glodrik\.platform\.inventory\_host \- Manage hosts of an inventory\.
* glodrik\.platform\.inventory\_source \- Manage sources of an inventory\.
* glodrik\.platform\.job\_cancel \- Cancel a job\.
* glodrik\.platform\.job\_launch \- Launch a template\.
* glodrik\.platform\.job\_wait \- Wait for a job\.
* glodrik\.platform\.library\_collection \- Manage collections and roles in the Library\.
* glodrik\.platform\.library\_namespace \- Manage namespaces of the Library\.
* glodrik\.platform\.library\_publish \- Publish a collection or a role in the Library\.
* glodrik\.platform\.library\_remote\_source \- Manage remote sources of the Library\.
* glodrik\.platform\.notification\_subscription \- Manage what a notifier notifies about\.
* glodrik\.platform\.notifier \- Manage notifiers\.
* glodrik\.platform\.object\_info \- Get information about objects\.
* glodrik\.platform\.organization \- Manage organizations\.
* glodrik\.platform\.project \- Manage projects\.
* glodrik\.platform\.report\_token \- Manage reporting tokens\.
* glodrik\.platform\.schedule \- Manage schedules\.
* glodrik\.platform\.settings \- Manage Glodrik\'s settings\.
* glodrik\.platform\.sync \- Sync a project\, an inventory source or a remote source\.
* glodrik\.platform\.team \- Manage teams\.
* glodrik\.platform\.template \- Manage templates\.
* glodrik\.platform\.user \- Manage users\.
* glodrik\.platform\.user\_group \- Manage groups of users\.
* glodrik\.platform\.webhook\_secret \- Manage the webhook secrets of a project\.
* glodrik\.platform\.worker \- Manage workers\.
