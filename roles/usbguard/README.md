# usbguard

Ansible role to manage USBGuard, a software for implementing USB device authorization policies.

When the rule file is missing or empty and the `RuleFolder` set in `usbguard-daemon.conf` holds no
files, the role writes a policy generated from the devices connected at that moment, allowing them. Devices
plugged in later are handled by `usbguard_inserteddevicepolicy` and the generated rules. A change
to the policy or to `usbguard-daemon.conf` restarts the service before the role ends, which also runs
any handlers already notified by earlier roles.

## Requirements

- Ansible-core >= 2.18

## Supported platforms

| Platform | Versions |
| --- | --- |
| Debian | trixie |
| EL | 10 |
| Ubuntu | resolute |

## Role variables

Defined in `roles/usbguard/defaults/main.yml`.

| Variable | Default | Description |
| --- | --- | --- |
| `usbguard_auditbackend` | `"LinuxAudit"` | USBGuard audit events log backend. |
| `usbguard_auditfilepath` | `"/var/log/usbguard/usbguard-audit.log"` | USBGuard audit events log file path. |
| `usbguard_authorizeddefault` | `"none"` | Default authorized controller devices. |
| `usbguard_configuration_file` | `"/etc/usbguard/usbguard-daemon.conf"` | USBGuard configuration file path. |
| `usbguard_devicemanagerbackend` | `"uevent"` | Which device manager backend implementation to use. |
| `usbguard_deviceruleswithport` | `false` | Generate device specific rules including the 'via-port' attribute. |
| `usbguard_hidepii` | `false` | Hide personally identifiable information such as device serial numbers and hashes of descriptors from audit entries. |
| `usbguard_implicitpolicytarget` | `"block"` | How to treat USB devices that don’t match any rule in the policy. |
| `usbguard_inserteddevicepolicy` | `"apply-policy"` | How to treat USB devices that are already connected after the daemon starts. |
| `usbguard_ipcaccesscontrolfiles` | `"/etc/usbguard/IPCAccessControl.d/"` | The files at this location will be interpreted by the daemon as IPC access control definition files. |
| `usbguard_ipcallowedgroups` | `["plugdev", "root", "wheel"]` | A list of groupnames that the daemon will accept IPC connections from. |
| `usbguard_ipcallowedusers` | `["root"]` | A list of usernames that the daemon will accept IPC connections from. |
| `usbguard_presentcontrollerpolicy` | `"keep"` | How to treat USB controller devices that are already connected when the daemon starts. |
| `usbguard_presentdevicepolicy` | `"apply-policy"` | How to treat USB devices that are already connected when the daemon starts. |
| `usbguard_restorecontrollerdevicestate` | `false` | Control whether the daemon will try to restore the attribute values to the state before modification on shutdown. |
| `usbguard_rulefile` | `"/etc/usbguard/rules.conf"` | USBGuard rule file path. |

## Tasks

`tasks/main.yml` executes, in order:

1. Stat USB device directory
2. Install and configure USBGuard
3. Debian family USBGuard installation
4. RedHat family USBGuard package installation
5. Create the initial USBGuard policy
6. Stat USBGuard rule file
7. Read the USBGuard daemon configuration
8. Find USBGuard rule fragments
9. Generate and write the USBGuard policy
10. Generate USBGuard policy
11. Write policy
12. Configure RuleFile
13. Configure ImplicitPolicyTarget
14. Configure PresentDevicePolicy
15. Configure PresentControllerPolicy
16. Configure InsertedDevicePolicy
17. Configure AuthorizedDefault
18. Configure RestoreControllerDeviceState
19. Configure DeviceManagerBackend
20. Configure IPCAllowedUsers
21. Configure IPCAllowedGroups
22. Configure IPCAccessControlFiles
23. Configure DeviceRulesWithPort
24. Configure AuditBackend
25. Configure AuditFilePath
26. Configure HidePII
27. Start and enable USBGuard
28. Restart USBGuard before the role ends

## Handlers

- Restart USBGuard

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - konstruktoid.hardening.usbguard
```

## Tags

`almalinux`, `cis`, `debian`, `disa`, `hardening`, `security`, `system`, `systemd`, `ubuntu`

## License

Apache-2.0
