# password_management

Configures PAM (`common-auth`, `common-account`, `common-password`, `faillock`, `pwhistory`, `pwquality`, `passwdqc`, and the `authselect` features on EL) and system-wide crypto-policies to enforce password quality requirements, a check against compromised passwords, hashing algorithm, account lockout, and FIPS mode.

With `crypto_policy` set to `FIPS`, the role uses `fips-mode-setup` where it exists. EL 10 does not
ship it, FIPS mode can only be enabled when the system is installed, so there the role sets the
FIPS crypto policy when the kernel already runs in FIPS mode and fails otherwise. These steps, and
the kernel check, only run when `/etc/crypto-policies/config` does not already hold the configured
policy, so a host whose policy is already `FIPS` is not checked again.

## Requirements

- Ansible-core >= 2.18

## Supported platforms

| Platform | Versions |
| --- | --- |
| Debian | trixie |
| EL | 10 |
| Ubuntu | resolute |

## Role variables

Defined in `roles/password_management/defaults/main.yml`.

| Variable | Default | Description |
| --- | --- | --- |
| `common_account_template` | `"etc/pam.d/common-account.j2"` | PAM common-account template location. |
| `common_auth_template` | `"etc/pam.d/common-auth.j2"` | PAM common-auth template location. |
| `common_password_template` | `"etc/pam.d/common-password.j2"` | PAM common-password template location. |
| `manage_faillock` | `true` | If True, enable and manage faillock. |
| `faillock` | mapping, see below | Faillock configuration options. |
| `faillock_conf_template` | `"etc/security/faillock.conf.j2"` | faillock.conf template location. |
| `manage_pwquality` | `true` | If True, enable and manage pwquality. |
| `pwquality` | mapping, see below | pwquality configuration options, built from the `pwquality_*` variables. |
| `pwquality_dcredit` | `0` | The maximum credit for having digits in the new password. |
| `pwquality_dictcheck` | `true` | Check whether the password matches a word in a dictionary. |
| `pwquality_dictpath` | `""` | The path to the dictionary file used for password strength checking. |
| `pwquality_difok` | `8` | The number of characters that must be different between the new password and the old one. |
| `pwquality_enforce_for_root` | `true` | The module will return error on failed check even if the user changing the password is root. |
| `pwquality_enforcing` | `true` | Reject the password if it fails the checks, otherwise only print the warning. |
| `pwquality_gecoscheck` | `true` | Check whether the password matches a word in the GECOS field of the user account. |
| `pwquality_lcredit` | `0` | The maximum credit for having lowercase letters in the new password. |
| `pwquality_local_users_only` | `true` | The module will not test the password quality for users that are not present in the `/etc/passwd` file. |
| `pwquality_maxclassrepeat` | `0` | Reject passwords which contain more than N consecutive characters of the same class. |
| `pwquality_maxrepeat` | `3` | Reject passwords which contain more than N consecutive characters. |
| `pwquality_maxsequence` | `3` | Reject passwords which contain monotonic character sequences longer than N. |
| `pwquality_minclass` | `0` | The minimum number of character classes that must be present in the new password. |
| `pwquality_minlen` | `15` | The minimum length of the new password. |
| `pwquality_ocredit` | `0` | This is the maximum credit for having other characters in the new password. |
| `pwquality_retry` | `3` | The number of times the user is allowed to retry entering a password that passes the checks. |
| `pwquality_ucredit` | `0` | The maximum credit for having uppercase letters in the new password. |
| `pwquality_usercheck` | `true` | Check whether the password (with possible modifications) contains the user name in some form. |
| `pwquality_usersubstr` | `3` | Check whether the password contains a substring of at least N length |
| `pwquality_conf_template` | `"etc/security/pwquality.conf.j2"` | pwquality.conf template location. |
| `login_template` | `"etc/pam.d/login.j2"` | login template location |
| `set_crypto_policy` | `true` | Set and use cryptographic policies if `/etc/crypto-policies/config` exists and `set_crypto_policy: true`. |
| `crypto_policy` | `""` | The cryptographic policy to set if `set_crypto_policy: true`. If empty, the policy of the host is kept, except that `LEGACY` is replaced by `DEFAULT`. |
| `manage_pam` | `true` | If True, manage PAM configuration files. |
| `password_remember` | `24` | The number of previous passwords to remember and not allow the user to reuse. |
| `password_remember_enforce_for_root` | `true` | If True, the password history also applies when root changes a password. |
| `password_sha512_rounds` | `65536` | The number of hashing rounds when the algorithm is sha512. |
| `password_yescrypt_cost_factor` | `11` | The cost factor when the hashing algorithm is yescrypt. 11 needs 1 GiB of free memory for each password that is set or checked, see [Memory](#memory). |
| `manage_password_filter` | `true` | If True, reject new passwords that are in a list of compromised passwords. Requires `manage_pam`, and on EL a selected `authselect` profile. Only warns if `pwquality_enforcing` is false, or for root if `pwquality_enforce_for_root` is false. |
| `password_filter_file` | `""` | Path on the managed host to a filter file created with `pwqfilter`. If empty, the role builds one from the password list it installs. |

On EL, the PAM stack is generated by `authselect`. When a profile is selected, the role enables
the `with-faillock` (if `manage_faillock` is true), `with-pwhistory` and `without-nullok` features
if the profile offers them. Without a selected profile, `faillock.conf` and `pwhistory.conf` are
written but not used. `password_remember` is written to `/etc/security/pwhistory.conf`, with
`enforce_for_root` if `password_remember_enforce_for_root` is true.

`faillock` default value:

```yaml
admin_group: ''
audit: true
deny: 5
dir: /var/run/faillock
even_deny_root: true
fail_interval: 900
local_users_only: true
no_log_info: false
nodelay: true
root_unlock_time: 600
silent: false
unlock_time: 600
```

Set a `pwquality_*` variable to change a single option. Overriding the `pwquality` mapping replaces
all of it, so every key has to be present, and the `pwquality_*` variables are then ignored.

## Password policy

The defaults follow the direction of NIST SP 800-63B-4: at least 15 characters, no required character
classes, no expiry, and a check against a list of compromised passwords. They do not meet benchmarks that
require character classes or expiry. To follow such a benchmark, set the values it asks for, and also run the
[`login_defs`](../login_defs/README.md) role, which sets the password ageing of new accounts. Existing accounts
have to be changed with `chage`. For example:

```yaml
login_defs_pass_max_days: 180
login_defs_pass_min_days: 1
pwquality_dcredit: -1
pwquality_lcredit: -1
pwquality_maxclassrepeat: 4
pwquality_minclass: 4
pwquality_ocredit: -1
pwquality_ucredit: -1
```

### Memory

yescrypt needs 1 GiB of free memory for each password that is set or checked with cost factor 11, and half of
that for each step down. With less free memory password changes and password logins fail. Hosts need at least
2 GiB of memory with the default. Lower `password_yescrypt_cost_factor` on smaller hosts, or where many users
log in with a password at the same time. Existing hashes keep their cost until the password is changed.

### Compromised passwords

`pam_passwdqc` rejects a new password that is in the filter file. The check is
offline and compares the whole password. Passwords longer than 256 characters are also rejected. Only new
passwords are checked, stored hashes cannot be.

By default the filter holds the list shipped with the role, about 329 000 passwords. About 90 000 of them have
at least 15 characters, most of them from the 10 million most common passwords in
[Pwdb-Public](https://github.com/ignis-sec/Pwdb-Public). `scripts/build_password_list.py` in the repository
adds them to the list, without email addresses, phone numbers and similar entries.

The list misses many compromised passwords, and no list catches simple variations such as `Summer2026Summer!`.
For better coverage, build a filter from the
[Pwned Passwords](https://haveibeenpwned.com/Passwords) NTLM hashes, copy it to the hosts and set
`password_filter_file`:

```shell
pwqfilter --create="$(( $(wc -l < ntlm-hashes.txt) * 11 / 10 ))" --hash-ntlm-cp1252 --pre-hashed --output=pwned.pwq < ntlm-hashes.txt
```

`--create` sets the capacity, which has to be larger than the number of hashes.

The role fails before it changes the PAM configuration if the file is missing, empty, truncated, not a filter,
or created from hashes without a `--hash-*` option.

On EL `passwdqc` is only available from EPEL, so the role installs `epel-release` unless `pam_passwdqc`
and `passwdqc-utils` are already installed. Without access to EPEL, install the two packages from a
repository of your own, or set `manage_password_filter` to `false`. Roles that add repositories have to
run before any package upgrade, see the [`package_management`](../package_management/README.md) role.

`authselect` has no feature for `pam_passwdqc`, so the role adds it to `/etc/pam.d/system-auth` and
`/etc/pam.d/password-auth` directly. Run the role again after `authselect` has regenerated the files.
The filter is not used for users who are not in `/etc/passwd`, or without a selected `authselect` profile.

## Tasks

`tasks/main.yml` executes, in order:

1. Set crypto-policies config as fact
2. Stat crypto-policies config
3. Set config fact
4. Get PAM version
5. Gather package facts
6. Get libpam version in Debian family
7. Get libpam version in RedHat family
8. Set hashing algorithm for password (yescrypt|sha512)
9. Update current facts
10. Configure faillock.conf
11. Add cracklib password list
12. Get the selected authselect profile
13. Warn that the password filter is not used
14. Configure the compromised password filter
15. Set the password filter path
16. Set the pam_passwdqc options
17. Install epel-release for passwdqc
18. Install the password filter tools
19. Stat the password list and the password filter
20. Build the password filter
21. Get the password filter status
22. Get the password filter size
23. Check that the password filter is complete and not empty
24. Install the passwdqc PAM module
25. Debian OS family PAM configuration
26. Configure common-password
27. Configure common-auth
28. Configure common-account
29. Configure login
30. RedHat OS family PAM configuration
31. Get the features of the authselect profile
32. Enable authselect features
33. Check RedHat PAM files for nullok removal
34. Remove 'nullok'
35. Set hashing algorithm for password
36. Set rounds
37. Read the authselect PAM files
38. Check that the PAM files use pam_pwquality
39. Configure the password filter in the PAM files
40. Configure pwhistory.conf
41. Install and configure pwquality
42. Install pwquality
43. Configure pwquality
44. Stat libuser configuration
45. Set libuser crypt_style
46. Set crypto policy
47. Check for the LEGACY crypto policy
48. Replace the LEGACY crypto policy
49. Get crypto-policies value
50. Update crypto-policies
51. Enable FIPS mode
52. Read the kernel FIPS mode
53. Stat fips-mode-setup
54. Fail when FIPS mode cannot be enabled on a running system
55. Set the FIPS crypto policy
56. Set FIPS mode
57. Add local information to password list
58. Get all local user accounts
59. Add local usernames to password list

## Handlers

- Update Debian cracklib
- Update RedHat cracklib

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - konstruktoid.hardening.password_management
```

## Tags

`almalinux`, `cis`, `debian`, `disa`, `hardening`, `security`, `system`, `systemd`, `ubuntu`

## License

Apache-2.0. The password list contains entries from Pwdb-Public, which has an MIT license, see
[`files/LICENSE.Pwdb-Public`](files/LICENSE.Pwdb-Public).
