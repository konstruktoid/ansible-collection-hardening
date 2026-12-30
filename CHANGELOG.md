# Change Log

## Unreleased

- Security, breaking: the `kernel_modules` role now also blocks `sch_drr`, which the public exploit for the `tc` qdisc
  re-grafting flaw disclosed on 2026-12-26 needs. The flaw had no CVE and no merged fix on 2026-12-30. The block stops
  that exploit but is not a fix. Hosts that use the DRR queueing discipline must remove the module from
  `misc_modules_blocklist`.
- Security, breaking: the `packages` role now removes `accountsservice`, which unprivileged users can use to exploit
  CVE-2026-150246 in shadow-utils. Desktop environments depend on it and are removed with it. Override
  `packages_blocklist` without the entry on hosts that have a desktop. Update shadow-utils, `passwd` on the Debian
  family, on all hosts.

## 0.8.0 (2026-12-30)

- Deprecated: Ansible Galaxy support, because of the
  [security incident at galaxy.ansible.com](https://forum.ansible.com/t/galaxy-ansible-com-currently-down/47041). Install the
  collection from GitHub instead. The Galaxy metadata in `galaxy.yml` is still updated.
- Security, breaking: new password defaults, in the direction of NIST SP 800-63B-4. Passwords no longer
  expire and character classes are no longer required. Benchmarks that require either will report findings
  until the old values are set:
  - `login_defs.pass_max_days` from `60` to `99999`, and `login_defs.pass_min_days` from `1` to `0`
  - `pwquality.minclass` and `pwquality.maxclassrepeat` from `4` to `0`
  - `pwquality.dcredit`, `lcredit`, `ocredit` and `ucredit` from `-1` to `0`

  Existing accounts keep the ageing they were created with. To remove it, run
  `chage --maxdays 99999 --mindays 0 <user>`.
- Security, breaking: the `password_management` role now rejects new passwords that are in a list of
  compromised passwords, using `pam_passwdqc`. The default list is the one shipped with the role. Set
  `password_filter_file` to use a larger one, or `manage_password_filter` to `false` to turn the check off.
  On EL the role now installs `epel-release` and `passwdqc` from EPEL, unless `pam_passwdqc` and
  `passwdqc-utils` are already installed, and fails if it cannot.
- Security, breaking: the `kernel` role now sets `init_on_free=1`, with the new `kernel_init_on_free` variable, and
  `enable_page_poisoning` and `slub_debugger_poisoning` default to `false`. `slub_debug=P` made the kernel print
  unhashed addresses, and `page_poison=1` makes the kernel ignore `init_on_free`. The role removes `slub_debug=P`
  from hosts hardened by earlier releases. Reboot to apply the change. The RHEL 10 STIG also requires
  `page_poison=1` (RHEL-10-701000), see the role README before setting it.
- Security, breaking: the `sysctl` role now sets `kernel.kexec_load_disabled` to `1`. kdump and `systemctl kexec`
  can no longer load a kernel image, and the value cannot be changed back without a reboot. An image that is
  already loaded stays usable until then. If you override `generic_sysctl_settings`, add the key to your mapping.
- Security, breaking: the `sysctl` role now sets `kernel.perf_event_paranoid` to `4` on Debian and Ubuntu, and accepts
  the values `3` and `4`. Unprivileged users can then not use `perf_event_open()`. The old value, `2`, was lower than
  the default of those kernels and exposed flaws such as CVE-2026-89791 and CVE-2026-146294. EL keeps `2`, as
  RHEL-10-701040 requires. If you override `generic_sysctl_settings`, change the key in your mapping. On Ubuntu, `3`
  gives no more protection than `2`.
- Security, breaking: the `disable_wireless` role now blocks the `cfg80211` and `mac80211` kernel modules, with the new
  `disable_wireless_modules_blocklist` variable. Before this change the role did nothing on hosts without
  NetworkManager, and on the others a Wi-Fi driver could load again after a reboot. Reboot to apply the change. A host
  that is managed over Wi-Fi loses its network connection.
- Security, breaking: the `kernel_modules` role now also blocks `6lowpan`, `act_gate`, `amt`, `gtp`, `ieee802154`,
  `l2tp_core`, `memstick`, `videodev` and `x25`, because of flaws published on 2026-12-22. Hosts that use L2TP, GTP or
  AMT tunnels, or any video capture device, must remove the module from the list that contains it. The role README
  lists what each module disables.
- Security, breaking: `crypto_policy` in the `password_management` role now defaults to an empty string, which
  keeps the crypto policy of the host and only replaces `LEGACY` by `DEFAULT`. The old default, `DEFAULT`, also
  replaced stricter policies such as `FUTURE`, `FIPS` and `DEFAULT:NO-SHA1`. Set `crypto_policy: DEFAULT` to keep
  the old behaviour.
- Security, breaking: on Ubuntu, the `package_management` role now also changes the default APT mirrors of cloud-init to
  HTTPS when `package_management_https_sources` is enabled. The first boot of an instance deployed from a hardened
  image changed the APT sources back to HTTP. cloud-init no longer selects a regional or cloud provider mirror by
  default. New instances that cannot reach `archive.ubuntu.com` and `security.ubuntu.com`, or `ports.ubuntu.com` on
  other architectures than `amd64` and `i386`, over HTTPS need a mirror in the user data. Mirrors set there still apply.
- Security, breaking: the `ufw` and `firewalld` roles now set `net.netfilter.nf_conntrack_frag6_low_thresh` and
  `net.netfilter.nf_conntrack_frag6_high_thresh` to `0`, so connection tracking drops all IPv6 fragments. This mitigates
  CVE-2026-157642 (BunkerBuster), which lets a remote host reach ports that the IPv6 firewall blocks, on kernels without
  the fix. Incoming and forwarded fragmented IPv6 traffic, such as large DNS replies over UDP and some VPN traffic, is
  lost. Containers with their own network namespace keep the kernel defaults and are not covered. If you override
  `conntrack_sysctl_settings` or `firewalld_conntrack_sysctl_settings`, add both keys to your mapping, with the low
  threshold first. The role READMEs describe how to allow fragments again.
- Security: added 84 294 leaked passwords of at least 15 characters to the password list. Only 5 823 of the
  old entries were long enough to be chosen with the default minimum length. Nothing was removed.
- Security: the `sysctl` role now also writes the redirect settings for interfaces that already exist. Before this
  change they kept the kernel default, so a host accepted IPv4 redirects until it was rebooted, and IPv6 redirects
  after a reboot too, although `accept_redirects` was set to `0`. `net.ipv4.ip_forward` is now written first,
  because a change of it resets `net.ipv4.conf.all.accept_redirects`.
- Security: the `kernel_modules` role now rebuilds the initramfs of every installed kernel. Before this change it
  rebuilt one, so a host that booted another kernel could load a blocked module early in the boot. The files that the
  role writes have a new comment, so the first run after the upgrade rebuilds the images of existing hosts. A rebuild
  that failed is now repeated by the next run.
- Every option in the `login_defs` and `pwquality` mappings now has a variable of its own, for example
  `login_defs_pass_max_days` and `pwquality_minlen`, so one value can be changed without repeating the
  mapping. Playbooks that override a whole mapping keep working.
- The password hashing rounds, `INACTIVE` in `/etc/default/useradd` and `enforce_for_root` for the password
  history are now variables: `password_sha512_rounds`, `password_yescrypt_cost_factor`,
  `login_defs_sha_crypt_min_rounds`, `login_defs_sha_crypt_max_rounds`, `login_defs_yescrypt_cost_factor`,
  `useradd_inactive` and `password_remember_enforce_for_root`. The defaults are unchanged.
- Documented that the default yescrypt cost factor, 11, needs 1 GiB of free memory for each password that is
  set or checked. Password changes and logins can fail on hosts with less than 2 GiB of memory.
- The `sysctl` role now also sets `net.ipv4.conf.all.forwarding`, `net.ipv4.conf.default.forwarding`,
  `net.ipv4.conf.all.route_localnet` and `net.ipv6.conf.default.forwarding` to `0`, as the CIS Benchmarks
  require (`route_localnet` only on Debian and Ubuntu). These are the kernel defaults. If you copied the
  `ipv4_sysctl_settings` mapping to set `net.ipv4.ip_forward` to `1`, set both new IPv4 forwarding keys to `1` if
  you add them. `0` turns forwarding off again, for all interfaces or for those created later.
- `net.ipv4.conf.all.secure_redirects` and `net.ipv4.conf.default.secure_redirects` now default to `0`, as in the
  CIS Benchmarks. The values have no effect while `shared_media` is `1`, which is the default.
- Fixed the `kernel_modules` role failing with `src (or content) is required` when `fs_modules_blocklist`,
  `misc_modules_blocklist` or `net_modules_blocklist` was empty.
- The documentation now installs and verifies the collection from GitHub instead of Ansible Galaxy.

## 0.7.0 (2026-12-17)

- Security, breaking: `ufw_admin_net` and `firewalld_admin_net` now default to an empty list, and
  the `ufw` and `firewalld` roles fail before changing anything when the list is empty and
  `ufw_ports`/`firewalld_ports` is not. The old defaults, `192.168.0.0/24` and `192.168.1.0/24`,
  blocked SSH from every other network and allowed it from any host on those common LAN ranges.
  Set the variable to the networks that administer the host.
- Security, breaking: removing a network from `ufw_admin_net` or `firewalld_admin_net` now revokes its
  access. `ufw` deletes its managed incoming rules that no longer match the configuration. `firewalld`
  removes permanent and runtime rich rules in `firewalld_zone` that accept a TCP source on a port in
  `firewalld_ports` but are not configured, including hand written ones of that form. `firewalld` does
  not remove rules for a port that is no longer listed in `firewalld_ports`.
- Security, breaking: on EL the `password_management` role now enables the `authselect` features
  `with-faillock`, `with-pwhistory` and `without-nullok` when an `authselect` profile is selected.
  Before this change `faillock.conf` was written but `pam_faillock` was not in the PAM stack, and
  `password_remember` was not applied, so failed logins never locked an account and old passwords
  could be reused. Accounts, root included, are now locked after `faillock.deny` failures. The role
  also writes `password_remember` and `enforce_for_root` to `/etc/security/pwhistory.conf` on all
  platforms.
- Security, breaking: the `ssh` role now always writes `RequiredRSASize` on OpenSSH 9.1 and later,
  set by the new `sshd_required_rsa_size_auth` variable (default: `sshd_required_rsa_size`, `4096`).
  Before this change the directive was only written when `use_crypto_policies` was `false`, so with
  the defaults sshd on Debian and Ubuntu accepted RSA keys down to OpenSSH's built-in minimum of
  1024 bits. The attack in
  [ePrint 2026/2131](https://eprint.iacr.org/2026/2131) forges 1024-bit RSA signatures without
  factoring the key, and puts the security of RSA 15 to 30 bits below the factoring-based estimates
  for 1024 to 4096-bit keys. Both results assume temporary access to a raw RSA signing or decryption
  oracle, and the abstract does not mention SSH, so this change is hardening, not a fix for an attack
  the paper demonstrates on SSH. Users whose RSA keys are smaller than 4096 bits can no
  longer log in: replace them with Ed25519 keys or RSA keys of at least 4096 bits. RSA host
  keys passed in `sshd_host_keys_files` must meet the same minimum, or sshd will not load them.
  `sshd_required_rsa_size` is still the size of generated RSA host keys. A larger value now also raises
  the accepted minimum unless `sshd_required_rsa_size_auth` is set, and the role fails if it
  is smaller than `sshd_required_rsa_size_auth`. The role also fails if
  `sshd_required_rsa_size_auth` is below `4096`. The value overrides a system crypto policy, so if yours
  requires a larger RSA key, set `sshd_required_rsa_size_auth` at least as high.
- Security, breaking: the `ssh` role now also writes `RequiredRSASize` to `/etc/ssh/ssh_config` on
  OpenSSH 9.1 and later, using `sshd_required_rsa_size_auth`. Connections from hardened hosts to servers
  with smaller RSA keys or certificates now fail. A user's own ssh configuration can override this.
- Breaking: the `ssh` role now ignores `use_crypto_policies` on the Debian OS family. Debian and Ubuntu
  have no system crypto policy for sshd, so the default of `true` left OpenSSH's built-in algorithm lists
  in place there. The role's `sshd_ciphers`, `sshd_kex_algorithms`, `sshd_host_key_algorithms`,
  `sshd_macs` and `sshd_ca_signature_algorithms` are now always written, which drops for example
  `ecdsa-sha2-nistp256` host keys and `hmac-sha1` MACs. Clients that only support those algorithms can
  no longer connect. The ciphers, key exchange, host key and MAC lists also apply to the ssh client, so
  connections from these hosts to servers without them fail. To allow other algorithms, change the lists.
  Older, unsupported releases whose OpenSSH does not know the post-quantum names in `sshd_kex_algorithms`
  may now fail validation.
- Security, breaking: the `ssh` role's `sshd_allow_groups` now defaults to `wheel` on the RedHat OS family and
  stays `sudo` elsewhere. The previous default locked `wheel` administrators out of AlmaLinux hosts.
  With default variables, members of `wheel` can now log in over SSH there, and members of a locally
  created `sudo` group no longer can.
- Breaking: the `ssh` role's `sshd_match_*` entries and the `chrony` role's `chrony_sources` entries are now
  checked against `argument_specs`, so an entry with a missing or unknown key fails before anything
  is changed. Entries with extra keys, which were ignored before, now fail.
- Security: the `auditd` role comments out rules that point into a directory missing on the host.
  The kernel rejects such a rule, which failed `audit-rules.service` and left `auditd` stopped
  after a reboot, seen on Debian 13. To enable them, run the role again after the directory appears
  and reboot, since the rules are immutable by default. Containers are skipped, they do not load
  audit rules.
- Security: the `auditd` rules for `/etc/audisp`, `/etc/audit`, `/var/log/audit`, the `/etc/cron.*`
  directories, `/var/spool/cron/crontabs`, `/etc/postfix` and `/etc/init` now use `dir=` instead of
  `path=` where the directory exists, so changes to files inside it are recorded. Expect more audit
  events.
- Security: the new `sshd_update_moduli_checksum` variable lets `sshd_update_moduli` reject a
  downloaded moduli file that does not match a pinned checksum. The default URL follows the `main`
  branch of a repository, so without a checksum the file can change between runs.
- Security: set `Acquire::Retries "0";` through `apt_options` in the `package_management` role to
  mitigate CVE-2026-109518, APT root code execution by a package swapped during a retried download.
  Upgrade `apt` as well, this setting is not the fix. A transient download error now fails the APT
  run instead of being retried. If you override `apt_options`, add the option to your list.
- Security: the SLSA workflow now builds the collection archive and attests it next to the
  `roles/` checksum list, and attaches the archive to the GitHub release. Before this change the
  provenance covered only the checksum list, so the archive installed from Galaxy could not be
  verified. Publish the archive attached to the release to Galaxy, a locally built archive does not
  match the attested hash.
- The `automatic_updates` role derives the random reboot time margin from the inventory hostname, so
  the reboot time stays the same between runs.
- `crypto_policy: FIPS` no longer calls `fips-mode-setup` on EL 10, which does not ship it. When
  the kernel already runs in FIPS mode the role sets the FIPS crypto policy, otherwise it fails with
  a message that FIPS mode has to be enabled when the system is installed. The kernel check only
  runs when the configured crypto policy is not already set.
- The `aide` database tasks and the `auditd`, `disable_ipv6` and `selinux` GRUB tasks on the RedHat
  OS family now report `changed` when they change something. The GRUB tasks run only when a kernel
  entry needs the change.
- The `kernel_modules` role now owns the whole of `/etc/modprobe.d/blacklist-blocked.conf`, so removing
  a module from a blocklist also unblocks it. Lines added to that file by hand are removed.
- `login_defs.umask_value` now defaults to `umask_value` of the `umask` role. Both roles write
  `UMASK` in `/etc/login.defs`, so setting only `umask_value` made the two roles overwrite each
  other on every run.
- The `password_management` role now keeps a backup of `/etc/pam.d/common-account`, `common-auth`,
  `common-password` and `login` before replacing them. The files are still replaced as a whole, so
  entries added by other tools such as SSSD or a second factor have to be restored from the backup.
- The `postfix` role no longer writes a literal backslash before `$myhostname` in `smtpd_banner`.
- The `sudo` role now places the `pam_wheel` line in `/etc/pam.d/su` after `pam_rootok`, and moves a
  line written by an earlier release. Root can use `su` without being a member of `sudo_su_group`.
  Other users still have to be members.
- The molecule scenarios converge and verify the `timesyncd` role on Debian again, and `chrony` on
  AlmaLinux and Ubuntu. `timesyncd` had not been tested since `chrony` replaced it in the converge.
- The `automatic_updates` role gains `automatic_updates.upgrade_time`, which moves
  `apt-daily-upgrade.timer` or `dnf-automatic.timer` from the distribution's 06:00 with a drop-in
  (issue #149). On Debian and Ubuntu a reboot set by `reboot_from_time` can then follow the
  updates the same night instead of the next day. On EL, where dnf-automatic reboots straight after
  the upgrade when `reboot` is true, it moves that reboot too. It is empty by default, which leaves
  the distribution schedule. Changing or removing it can start an upgrade run within an hour,
  and on EL with `reboot` true a reboot, so apply the change in a maintenance window.
- The `ssh` role's `sshd_host_key_algorithms` now includes `rsa-sha2-512`, so plain RSA host keys keep
  working where the list is written. It is last, so the ssh client prefers Ed25519 and ECDSA host keys.
- The `package_management` role now changes `deb.debian.org`, `security.debian.org`,
  `archive.ubuntu.com`, `security.ubuntu.com` and `ports.ubuntu.com` APT sources from HTTP to HTTPS
  and installs `ca-certificates`. Set `package_management_https_sources: false` if a caching proxy
  needs to read the traffic. Other mirrors and third-party repositories are not changed.
- Validate `/etc/ssh/ssh_config` before the `ssh` role replaces it, using `ssh -F <file> -G localhost`
  so an invalid client configuration is rejected instead of written. The check is bounded to ten
  seconds with `timeout`, because `ssh -G` runs any `Match exec` command in an included drop-in.
  When `/usr/bin/ssh` is not
  installed the check is a no-op, because there is no client to parse the file.
- Validate `/etc/ssh/sshd_config` with `sshd -T` when the `ssh` role removes a duplicate `Subsystem`
  line, as the other `sshd_config` tasks already do.
- Stop the `aide` role adding a second daily check where the distribution ships its own.
  `aide-common` renamed `/etc/cron.daily/aide` to `/etc/cron.daily/dailyaidecheck` in 0.18.6-2
  and ships and enables `dailyaidecheck.timer`, so on Debian trixie and Ubuntu resolute the role
  installed and enabled `aidecheck.timer` alongside it (issue #125). The role now skips
  `aidecheck.service` and `aidecheck.timer` when `/usr/lib/systemd/system/dailyaidecheck.timer`
  exists. It does not remove them from hosts converged by earlier releases. To do that, run
  `systemctl disable --now aidecheck.timer`, delete `/etc/systemd/system/aidecheck.service` and
  `/etc/systemd/system/aidecheck.timer`, and run `systemctl daemon-reload`.
- The `usbguard` role now restarts the daemon when its configuration changes, adds settings that are
  missing from the configuration file instead of skipping them, and writes the initial policy before
  starting the daemon. A restart applies the existing policy to connected devices, so a device plugged
  in after the policy was generated can be blocked.
- The collection archive no longer contains `OVERVIEW.md`, `PRESCRYB.md`, `SECURITY.md` or
  `requirements.yml`. `ansible-galaxy` installs the required collections from the collection metadata.

## 0.6.1 (2026-11-22)

- Set the collection version in `galaxy.yml` to `0.6.1`. The `v0.6.0` tag was cut while
  `galaxy.yml` still read `0.5.0`, so that release built as `konstruktoid-hardening-0.5.0` and
  the changes listed below were never published under a version of their own. This release
  contains no other changes. `galaxy.yml` and `CHANGELOG.md` are the only places in the
  repository that record the version, keep them in step when tagging.

## 0.6.0 (2026-11-19)

- Security fix: `ufw_rate_limit: true` in the `ufw` role no longer runs `ufw limit in on <iface>`
  for every physical interface. That rule had no port or source, so it accepted all incoming
  traffic on those interfaces and bypassed both the default deny and `ufw_admin_net` (issue #120).
  The role now deletes that rule on every run, which also cleans up hosts converged by earlier
  releases. `ufw_rate_limit` only rate limits the `ufw_admin_net` to `ufw_ports` rules. Anything
  that relied on the open rule must be allowed explicitly.

- Add `sudo_su_group` to the `sudo` role (default `sugroup`) to select the group allowed to use
  `su` through `pam_wheel`. The role does not migrate members. Before changing the setting, add
  users who need `su` access to the new group. The Molecule scenarios set it to `suadmin`.
- Add `dns_domains` to the `resolvedconf` role (default `[]`) to write search domains as
  `Domains=` in `resolved.conf`; the line is omitted when the list is empty.
- Restrict symlinked compilers in the `compilers` role. The `find` task used `file_type: file`,
  which never matches symlinks, so on Debian and Ubuntu `gcc`, `cc`, `as` and `gcc-[0-9]*`
  stayed `0755` and only `make` was restricted. Matches are now resolved to the regular files
  they point to, de-duplicated, and `0750` is applied to those files, with the
  `dpkg-statoverride` entry and DNF post-transaction action recorded against the same files.
  Symlinks in `/snap/bin` are skipped. A name in `compilers` that links to a multi-call
  binary, such as `ccache`, now restricts that binary for non-root users. The Molecule verify
  play follows the same rule and no longer skips symlinks, and the Molecule prepare play
  installs `gcc`, `make` and `binutils` so the check has files to test (issue #110).
- Block the `af_alg`, `algif_hash`, `algif_rng`, `algif_skcipher`, `ebt_snat` and `tls` kernel
  modules in the `kernel_modules` role, for the CISA KEV entries added on 2026-09-18:
  CVE-2025-39964 in the shared AF_ALG core (`algif_aead` was already blocked),
  CVE-2026-53266 in the ebtables SNAT target, and CVE-2025-39682 in the kernel TLS receive
  path. Hosts that use AF_ALG (for example `iwd`), ebtables SNAT on bridges, or kernel TLS
  (kTLS in nginx or HAProxy, NFS over TLS) must remove the module from the list that contains
  it; the role README describes how.
- Set `net.mptcp.enabled: 0` in the `sysctl` role's `generic_sysctl_settings`, so applications
  cannot open Multipath TCP sockets in the host network namespace. This removes the MPTCP
  listener path used by the public CVE-2026-98432 exploit but is not a fix for that flaw.

## 0.5.0 (2026-10-28)

- Add `PerSourcePenalties` to the generated `sshd_config` on OpenSSH 9.8 and later, set from
  the new `sshd_per_source_penalties` variable (default
  `crash:90 authfail:5 noauth:1 grace-exceeded:10 max:600`). Source addresses that crash
  sshd, fail authentication or exceed `LoginGraceTime` are refused for a growing period,
  capped at ten minutes.
- Add `invaliduser:` to `PerSourcePenalties` on OpenSSH 10.3 and later, set from the new
  `sshd_per_source_penalty_invaliduser` variable (default `30`, upstream default `5`), to
  slow down username spraying. Clients behind shared NAT that mistype a username are
  blocked for longer, still within the `max:` cap.
- Add `PerSourcePenaltyExemptList`, set from the new `sshd_per_source_penalty_exempt_list`
  variable (default `[]`, directive omitted). Use it for monitoring or jump hosts that
  must never be penalized.
- Block the `act_pedit`, `ah4`, `ah6`, `nlmon` and `pppoe` kernel modules in the
  `kernel_modules` role. The public ZDI-CAN-33367 `skb_zerocopy` root exploit needs
  `nlmon` and `act_pedit`, and DirtyAH6 (CVE-2026-80844) and PPPoEject (CVE-2026-68121)
  are reachable through `ah6` and `pppoe`. Hosts that use IPsec AH, PPPoE or `tc pedit`
  must remove the module from `kernel_modules_blocklist`; the role README describes how.
- Add the `auditd_syslog_plugin` variable (default `true`, unchanged behaviour) to the
  `auditd` role so the audit syslog plugin can be turned off, and reload auditd when the
  setting changes.
- Run `/usr/sbin/netplan` under sudo with `umask=0027` through
  `/etc/sudoers.d/019_netplan_umask` when netplan is installed, so the `root:systemd-network`
  files it generates stay readable by `systemd-networkd` without loosening the system-wide
  umask.
- Install `rng-tools` instead of `rng-tools5` on Debian releases after trixie, which renamed
  the package back.
- Correct `argument_specs.yml` defaults for dict variables in the `apparmor`,
  `automatic_updates`, `disable_ipv6`, `login_defs`, `logindconf`, `password_management` and
  `sysctl` roles, which were written as lists, document `apparmor_unenforced_flags_regex`,
  and bring the role README task lists in line with the tasks they run.
- Accept `yes`, `no`, `true` and `false` for `sshd_allow_tcp_forwarding` in the `ssh` role
  argument spec. The `sshd_config` template already handled them, but argument validation
  rejected them, and only `True`, `False`, `local`, `remote` and `all` passed. The README,
  argument spec and defaults now list the accepted values.
- Leave `.gitignore`, `extensions/`, `scripts/`, `tox.ini`, `requirements.txt` and
  `upstream-requirements.txt` out of the built collection; they are only used for development
  and testing.

## 0.4.0 (2026-09-07)

- Restrict `io_uring` in the `sysctl` role through the new `sysctl_io_uring_disabled`
  variable, default `2` (feature disabled for every user). The setting is written only when
  the running kernel exposes `/proc/sys/kernel/io_uring_disabled`, so older kernels are left
  untouched. `io_uring` has been the source of a long run of kernel privilege-escalation
  bugs; workloads that genuinely need it (recent container runtimes, some databases) must
  set the variable to `1` (CAP_SYS_ADMIN only) or `0`.
- Set `kernel.apparmor_restrict_unprivileged_io_uring` to `1` in the `apparmor` role, so
  `io_uring` is also denied to unconfined unprivileged processes on AppArmor kernels that
  predate `kernel.io_uring_disabled`.
- Set `kernel.apparmor_restrict_unprivileged_userns_force` to `1` in the `apparmor` role.
  This enforces user-namespace mediation on every confined application and ignores any
  `userns` allow rule in a profile, closing the profile-based bypass used by the 2026
  CrackArmor local-root disclosures (CVE-2026-23268, CVE-2026-23269 and CVE-2026-23403
  through CVE-2026-23411). Confined container or sandbox tooling whose profile deliberately
  allows unprivileged user namespaces needs the variable set back to `0`.
- Change three `kernel` role defaults to their strict values: `kernel_lockdown` from `false`
  to `"confidentiality"`, `allow_virtual_system_calls` from `true` to `false`
  (`vsyscall=none`) and `slub_debugger_poisoning` from `false` to `true`. Binary-only
  software built against very old glibc may need `vsyscall=emulate`; set
  `allow_virtual_system_calls: true` on those hosts.
- Disable needrestart's interpreter scanners in the `packages` role, behind the new
  `packages_needrestart_disable_interpscan` variable (default `true`), by writing
  `$nrconf{interpscan} = 0;` to `/etc/needrestart/conf.d/99-interpscan.conf`, named to sort
  after any vendor snippet so the override is the effective value. The Python,
  Ruby and Perl scanners parsed attacker-controlled process data and were the vector for
  local privilege escalation such as CVE-2024-48990 and CVE-2024-48991.
- Move the `packages` role's needrestart `restart` override to
  `/etc/needrestart/conf.d/99-restart.conf` (from `00-restart.conf`, which is now removed
  on upgrade) and anchor it with a `regexp`, so a higher-numbered vendor snippet cannot
  re-enable automatic service restarts.
- Mitigate SMTP smuggling in the `postfix` role (CVE-2023-51764) by adding
  `smtpd_data_restrictions = reject_unauth_pipelining` and
  `smtpd_discard_ehlo_keywords = chunking, silent-discard` to `main.cf`.
- Add `PerSourceMaxStartups` to the generated `sshd_config`, set from the new
  `sshd_per_source_max_startups` variable (default `10`). It caps unauthenticated
  connections per source address so one client cannot consume the whole `MaxStartups`
  budget. The directive requires OpenSSH 9.8, and the template emits it only when the
  installed version is new enough.
- Set an explicit `owner: root` and `group: root` alongside the existing `mode` on the
  files managed with `lineinfile`/`replace` in the `aide`, `auditd`, `paths`, `ufw`,
  `umask` and `usbguard` roles, so a pre-existing wrong owner is corrected rather than
  preserved. The `usbguard` daemon configuration file is also tightened to `0600`.
- Drop the `Update GRUB` handler notification from the `apparmor` role's `Configure
  pam_apparmor` task. Writing `/etc/pam.d/apparmor` does not change the kernel command line,
  so the GRUB rebuild it queued was spurious.
- Rename the `powertools_repo` register variable in the `package_management` role to
  `package_management_powertools_repo`, matching the role-name prefix convention.
- Molecule: run `cloud-init status --wait` as the login user before the first `become` in
  `resources/create_qemu.yml`, failing the create phase if cloud-init reports an error, and
  seed a `127.0.1.1` line into `/etc/hosts` from cloud-init
  `bootcmd`, so the first `sudo` no longer stalls on a hostname lookup while first-boot work
  is still running. Set an Ansible `timeout: 60` in the `default` and `prerelease`
  scenarios. Extend the `apparmor`, `auditd`, `packages`, `paths`, `postfix`, `ssh`,
  `sysctl`, `ufw`, `umask` and `usbguard` verifiers to cover the changes above. The `ssh`
  verifier skips the `sshd -T` GSSAPI and Kerberos assertions on OpenSSH builds compiled
  without that support (Debian 14 and newer), where the keywords are absent from the output.

## 0.3.2 (2026-08-19)

- Sync `build_ignore` in `galaxy.yml` with `.gitignore`, so that the built collection artifact
  no longer carries local development state. Directory patterns were written with a trailing
  slash (`.ansible/`, `.github/`), which `ansible-galaxy collection build` matches against
  paths without one, so those entries never took effect and the downloaded collections under
  `.ansible/` were bundled. `.gitignore` entries that had no `build_ignore` counterpart at all
  (`*.gz`, `molecule-logs/`, `.claude/`) are added, together with the local agent and linter
  configuration (`.agents`, `.ansible-lint`, `.ansible-lint-ignore`, `CLAUDE.md`). The artifact
  goes from 26M to 950K and now contains only files tracked in git. This release contains no
  other changes.

## 0.3.1 (2026-08-19)

- Set the collection version in `galaxy.yml` to `0.3.1`. The `v0.3.0` tag was cut while
  `galaxy.yml` still read `0.2.0`, so that release built as `konstruktoid-hardening-0.2.0` and
  the changes listed below were never published under a version of their own. This release
  contains no other changes. `galaxy.yml` and `CHANGELOG.md` are the only places in the
  repository that record the version, keep them in step when tagging.

## 0.3.0 (2026-08-18)

- Remove the unused `sshd_admin_net` variable from the `ssh` role. It is a leftover from
  `ansible-role-hardening`, where the role also managed the firewall, and it has had no effect
  since firewalling moved to the separate `ufw` and `firewalld` roles. Use `ufw_admin_net` or
  `firewalld_admin_net` to restrict which networks may connect.
- Make the `timesyncd` role stop and disable any other time synchronization service, listed in
  the new `timesyncd_conflicting_services` variable, and drop the `timedatectl set-ntp` task.
  On AlmaLinux and Ubuntu, which ship `chrony`, the role previously left both clients enabled:
  `systemd-timedated` selects the first unit in `/usr/lib/systemd/ntp-units.d/`, where
  `50-chrony*` sorts before `80-systemd-timesync`, so `timedatectl set-ntp true` disabled
  `systemd-timesyncd` again, and `chronyd.service` (`Conflicts=systemd-timesyncd.service`,
  started after `sysinit.target`) stopped it on the next boot. The NTP servers configured by
  the role were therefore never used on those platforms.
- Stop the `apparmor` role from enforcing profiles that declare `flags=(unconfined)`,
  `flags=(prompt)` or `flags=(default_allow)`. Note that hosts hardened with an earlier
  release keep the rewritten profiles on disk and have to be restored separately, for example
  with `apt-get install --reinstall apparmor apparmor-profiles`.
- Set `lock_timeout` on the `apt` handlers in the `automatic_updates` and `packages` roles,
  so that cleanup no longer fails when a package management service still holds the apt lock.
- Install `epel-release` during test preparation instead of mid-play, and document that
  repository adding roles have to run before the upgrade, so that the repository set is
  stable across both converges and the idempotence check on AlmaLinux no longer fails.
- Add `file_permissions` role, restricting the ownership and permissions of the account
  databases (`/etc/passwd`, `/etc/shadow`, `/etc/group`, `/etc/gshadow`, their backup files
  and `/etc/security/opasswd`) and of the bootloader configuration files.
- Extend `packages_blocklist` with the network server packages that remote vulnerability
  scanners fingerprint and report on: DNS (`bind`, `bind9`, `dnsmasq`), SNMP (`net-snmp`,
  `snmpd`), NFS (`nfs-kernel-server`), print (`cups`, `cups-browsed`, `cups-daemon`), SMB
  (`samba`), LDAP (`openldap-servers`, `slapd`), IMAP/POP3 (`cyrus-imapd`, `dovecot`,
  `dovecot-core`), DHCP (`dhcp-server`, `isc-dhcp-server`), proxy (`squid`), VNC
  (`tigervnc-server`), NIS (`nis`, `ypserv`), the remaining cleartext r-services
  (`rsh-redone-client`, `rsh-redone-server`, `rusersd`, `rwho`), `rsync-daemon` and the
  remaining telnet and TFTP server package names (`inetutils-telnetd`, `telnetd`,
  `tftp-server`). Override `packages_blocklist` on hosts that legitimately run any of these.
- Add `chrony` role, configuring `chrony` as a client only NTP daemon and as the single time
  synchronization service on the host: NTS authenticated sources only, `authselectmode require`,
  `minsources 3`, no NTP port, no command port and no `sourcedir`/`confdir` includes, so that a
  DHCP server cannot add unauthenticated sources. Serving time is opt-in behind
  `chrony_server_enabled`. The role ships no systemd drop-in, the packaged units are already
  hardened. It is the alternative to the `timesyncd` role, apply one or the other.
  The role also installs `ca-certificates`, which is not a dependency of the `chrony` package on
  the Debian family: NTS is TLS, and without a trust store every NTS-KE handshake fails with
  `The certificate issuer is unknown` and the host never synchronizes its clock.
- Extend `timesyncd_conflicting_services` with `chronyd-restricted.service` and
  `ntpd-rs.service`, so that switching a host to `systemd-timesyncd` also stops the restricted
  `chronyd` variant both families package, and `ntpd-rs`, which Debian trixie packages.
- Converge and verify the `chrony` role instead of the `timesyncd` role in the Molecule
  scenarios. Both roles disable the other one, so only one of them can be tested per host, and
  `chrony` is what the supported platforms ship. `extensions/molecule/tests/verify_timesyncd.yml`
  is kept for scenarios that select `timesyncd` instead.
- Replace the `trixie` only exception for `APT::Sandbox::Seccomp` in the `package_management`
  role with the new `apt_seccomp_broken_releases` variable, listing `forky` and `trixie`.
  APT's seccomp sandbox aborts the acquire methods on Debian 14 as well, leaving every later
  apt operation failing with `E:Method file has died unexpectedly!`. A release comparison is
  not usable here, Debian testing reports `ansible_distribution_major_version` as `n/a`.
- Compare the `sshd -T` output in `extensions/molecule/tests/verify_ssh.yml` with the keyword
  lowercased and the value unchanged, matching how the expected parameters are already
  normalized. Newer OpenSSH releases print the canonical mixed-case keyword names, so the
  previous exact line match failed on every parameter.
- Add the `prerelease` Molecule scenario and the `prerelease` tox environment, converging and
  verifying the same roles against AlmaLinux Kitten 10, the Ubuntu development release and
  Debian 14 `forky` daily images under QEMU. Platforms set the new `image_force` key, so the
  moving base images are refreshed on every run, and set `molecule_system_upgrade: false`, a new
  `resources/converge.yml` override: these archives publish between the two converges, so an
  upgrade fails the idempotence check on a moving target rather than on a role.
  `.github/workflows/molecule-prerelease.yml` runs it weekly and on demand, never on
  `pull_request`, so it cannot gate a merge.
- Update the test and workflow dependencies: `ansible-lint` 26.8, `molecule` 26.8, the tox
  `base_python` from 3.13 to 3.14, the collections installed for the Molecule runs
  (`ansible.posix` 2.2.2, `community.crypto` 3.3.0, `community.docker` 5.2.2,
  `community.general` 13.3.0) and the pinned GitHub actions. The requirements the collection
  places on its users, `requires_ansible`, the roles' `min_ansible_version` and the
  `dependencies` in `galaxy.yml`, are deliberately left alone: no imported collection or task
  needs a newer version.
- Repin `anthropics/claude-code-action` in `claude.yml` and `claude-code-review.yml`. The commit
  the workflows pinned no longer exists in that repository, the API answers `No commit found`
  for it, so both jobs referenced an action revision that cannot be resolved.
- Keep `slsa-framework/slsa-github-generator` referenced by its `v2.1.0` tag rather than by
  commit. The generator derives the builder ID it attests from the tag, and a commit reference
  makes the resulting provenance unverifiable.
- Replace `callback_whitelist: profile_tasks` with
  `callbacks_enabled: ansible.posix.profile_tasks` in every Molecule scenario. `ansible-core`
  removed the `callback_whitelist` name in favor of `CALLBACKS_ENABLED`, so the setting was
  ignored and the scenarios reported no task timings at all.

## 0.2.0 (2026-07-23)

- Add `firewalld` role.
- Add `llmr` and multicast sysctl options.
- Update collection support documentation to reflect what is actually supported.
- Harden GitHub Actions workflows (SLSA, least-privilege permissions, `author_association` gate).
- Add and update Claude Code verification loop tooling under `.claude/`.
- Remove Vagrant, dedup and improve testing.

## 0.1.1 (2026-07-10)

- Fix versioning.

## 0.1.0 (2026-07-09)

- Initial release of the project.
