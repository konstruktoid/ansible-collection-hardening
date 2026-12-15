# auditd

Install and configure auditd and manage audit rules on AlmaLinux, Debian, and Ubuntu.

Directories that exist on the host are watched with `dir=`, so changes to the files inside them are
recorded. A rule that points into a directory missing on the host is written as a comment, because
the kernel rejects it and one rejected rule stops `auditd` from starting at boot. A directory that
is a symbolic link is watched through its target. To enable a commented rule, run the role again
after the directory appears and reboot: with the default `auditd_enable_flag: 2` the rules are
immutable and only load at boot. Containers keep every rule, since they do not load audit rules.

## Requirements

- Ansible-core >= 2.18

## Supported platforms

| Platform | Versions |
| --- | --- |
| Debian | trixie |
| EL | 10 |
| Ubuntu | resolute |

## Role variables

Defined in `roles/auditd/defaults/main.yml`.

| Variable | Default | Description |
| --- | --- | --- |
| `auditd_action_mail_acct` | `"root"` | This option should contain a valid email address or alias. |
| `auditd_admin_space_left_action` | `"suspend"` | This parameter tells the system what action to take when the system has detected that it is starting to get low on disk space. |
| `auditd_apply_audit_rules` | `true` | If True, the role applies the auditd rules from the included template file. |
| `auditd_disk_error_action` | `"suspend"` | This parameter tells the system what action to take whenever there is an error detected when writing audit events to disk or rotating logs. |
| `auditd_disk_full_action` | `"suspend"` | This parameter tells the system what action to take when the system has detected that the partition to which log files are written has become full. |
| `auditd_enable_flag` | `2` | Set enabled flag for auditd service. |
| `auditd_flush` | `"incremental_async"` | When to flush the audit records to disk. |
| `auditd_ignore_errors` | `false` | If True, the audit daemon will ignore errors when reading rules from a file. |
| `auditd_max_log_file` | `20` | This keyword specifies the maximum file size in megabytes. When this limit is reached, it will trigger a configurable action. |
| `auditd_max_log_file_action` | `"rotate"` | This parameter tells the system what action to take when the system has detected that the max file size limit has been reached. |
| `auditd_mode` | `1` | Set failure mode. |
| `auditd_num_logs` | `5` | Specifies the number of log files to keep if rotate is given as the max_log_file_action. |
| `auditd_space_left` | `75` | If the free space in the filesystem containing log_file drops below this value (in mb), the audit daemon takes the action specified by space_left_action. |
| `auditd_space_left_action` | `"email"` | This parameter tells the system what action to take when the system has detected that it is starting to get low on disk space. |
| `auditd_syslog_plugin` | `true` | If True, the auditd syslog plugin is enabled and audit events are also sent to syslog. If False, the plugin is disabled. |
| `grub_audit_backlog_cmdline` | `"audit_backlog_limit=8192"` | Set the audit backlog limit in the GRUB command line. |
| `grub_audit_cmdline` | `"audit=1"` | Enable auditd in the GRUB command line. |
| `hardening_rules_template` | `"etc/audit/rules.d/hardening.rules.j2"` | auditd rules template location. |

## Tasks

`tasks/main.yml` executes, in order:

1. Configure auditd
2. Install audit package
3. Install initscripts
4. Install audit-rules
5. Ensure /etc/audit/rules.d exists
6. Configure Debian auditd GRUB cmdline
7. Configure RedHat auditd GRUB cmdline
8. Get kernel command lines
9. Add auditd arguments to the kernel command lines
10. Configure auditd action_mail_acct
11. Configure auditd admin_space_left_action
12. Configure auditd disk_error_action
13. Configure auditd disk_full_action
14. Configure auditd flush
15. Configure auditd max_log_file
16. Configure auditd max_log_file_action
17. Configure auditd num_logs
18. Configure auditd space_left
19. Configure auditd space_left_action
20. Configure auditd name_format
21. Configure auditd syslog plugin
22. Check which recent syscall names the audit userspace resolves
23. Set facts for the resolvable syscall names
24. Stat the directories watched by audit rules
25. Stat the targets of symlinked watched directories
26. Set the existing watched directories
27. Clear the pattern from an earlier run of the role
28. List the directories the audit rules depend on
29. Stat the directories the audit rules depend on
30. Set the pattern matching rules the kernel cannot load
31. Add auditd rules

## Handlers

- Generate auditd rules
- Enable auditd
- Gather service facts for auditd reload
- Signal auditd to reload its configuration
- Update GRUB

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - konstruktoid.hardening.auditd
```

## Tags

`almalinux`, `cis`, `debian`, `disa`, `hardening`, `security`, `system`, `systemd`, `ubuntu`

## License

Apache-2.0
