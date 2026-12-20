# login_defs

Configure /etc/login.defs settings to enforce secure account and password policy defaults on supported Linux systems.

## Requirements

- Ansible-core >= 2.18

## Supported platforms

| Platform | Versions |
| --- | --- |
| Debian | trixie |
| EL | 10 |
| Ubuntu | resolute |

## Role variables

Defined in `roles/login_defs/defaults/main.yml`.

| Variable | Default | Description |
| --- | --- | --- |
| `login_defs` | mapping, see below | login.defs configuration options, built from the variables below. |
| `login_defs_home_mode` | `"0700"` | The permissions assigned to a newly created user's home directory. |
| `login_defs_login_retries` | `5` | Maximum number of login retries in case of bad password. |
| `login_defs_login_timeout` | `60` | Max time in seconds for login. |
| `login_defs_pass_max_days` | `99999` | The maximum number of days a password may be used. 99999 means that passwords do not expire. |
| `login_defs_pass_min_days` | `0` | The minimum number of days allowed between password changes. |
| `login_defs_pass_min_length` | `15` | The minimum length of the new password. |
| `login_defs_pass_warn_age` | `7` | The number of days before password expiration that the user will be warned. |
| `login_defs_umask_value` | `"{{ umask_value \| default('0077') }}"` | The umask value, `umask_value` of the `umask` role if set. |
| `login_defs_usergroups_enabled` | `true` | If True, `userdel` removes the user's group if it is empty, and `useradd` creates a group with the name of the user. |
| `login_defs_sha_crypt_max_rounds` | `65536` | The maximum number of SHA rounds, `password_sha512_rounds` of the `password_management` role if set. |
| `login_defs_sha_crypt_min_rounds` | `10000` | The minimum number of SHA rounds. |
| `login_defs_yescrypt_cost_factor` | `11` | The yescrypt cost factor, `password_yescrypt_cost_factor` of the `password_management` role if set. |
| `login_defs_template` | `"etc/login.defs.j2"` | /etc/login.defs template location. |

Set a `login_defs_*` variable to change a single option. Overriding the `login_defs` mapping replaces all
of it, so every key has to be present, and the variables for those keys are then ignored.

`/etc/login.defs` only sets the password ageing of accounts created afterwards. Use `chage` to change
existing accounts.

## Tasks

`tasks/main.yml` executes, in order:

1. Get PAM version
2. Gather package facts
3. Get libpam version in Debian family
4. Get libpam version in RedHat family
5. Set hashing algorithm for password (yescrypt|sha512)
6. Configure login.defs

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - konstruktoid.hardening.login_defs
```

## Tags

`almalinux`, `cis`, `debian`, `disa`, `hardening`, `security`, `system`, `systemd`, `ubuntu`

## License

Apache-2.0
