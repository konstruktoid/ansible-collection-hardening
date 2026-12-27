# ssh

SSH installation and configuration.

## Requirements

- Ansible-core >= 2.18
- `community.crypto` collection
- `community.general` collection

## Supported platforms

| Platform | Versions |
| --- | --- |
| Debian | trixie |
| EL | 10 |
| Ubuntu | resolute |

## Role variables

Defined in `roles/ssh/defaults/main.yml`.

| Variable | Default | Description |
| --- | --- | --- |
| `ssh_config_template` | `"etc/ssh/ssh_config.j2"` | OpenSSH ssh_config template location. |
| `sshd_accept_env` | `"LANG LC_*"` | Specifies what environment variables sent by the client will be copied into the session. |
| `sshd_allow_agent_forwarding` | `false` | Specifies whether ssh-agent forwarding is permitted. |
| `sshd_allow_groups` | `["wheel"]` on the RedHat OS family, `["sudo"]` elsewhere | If specified, login is allowed only for users whose primary group or supplementary group list matches one of the patterns. |
| `sshd_allow_tcp_forwarding` | `false` | Specifies whether TCP forwarding is permitted: `yes` or `true`, `no` or `false`, `local`, `remote` or `all`. |
| `sshd_allow_users` | `[]` | If specified, login is allowed only for users whose user name matches one of the patterns. |
| `sshd_authentication_methods` | `"any"` | The authentication methods that must be successfully completed in order to grant access to a user. |
| `sshd_authorized_keys_file` | `""` | Specifies the file that contains the public keys used for user authentication, for example `/etc/ssh/authorized_keys/%u`. An empty value writes no `AuthorizedKeysFile` directive. When set it replaces the OpenSSH default lookup, so provision keys there first and keep the files root-owned and not writable by users. |
| `sshd_authorized_principals_file` | `"/etc/ssh/auth_principals/%u"` | Specifies a file that lists principal names that are accepted for certificate authentication. |
| `sshd_banner` | `"/etc/issue.net"` | The contents of the specified file are sent to the remote user before authentication. |
| `sshd_ca_signature_algorithms` | `["ecdsa-sha2-nistp384", "ecdsa-sha2-nistp521", "ssh-ed25519", "rsa-sha2-512"]` | Specifies which algorithms are allowed for signing of certificates by certificate authorities. Written to the sshd configuration when `use_crypto_policies` is false, and always on the Debian OS family. |
| `sshd_ciphers` | `["chacha20-poly1305@openssh.com", "aes256-gcm@openssh.com", "aes256-ctr"]` | Specifies the ciphers allowed. Written to the sshd and ssh client configuration when `use_crypto_policies` is false, and always on the Debian OS family. |
| `sshd_client_alive_count_max` | `1` | Sets the number of client alive messages which may be sent without sshd receiving any messages back from the client. |
| `sshd_client_alive_interval` | `200` | Sets a timeout interval in seconds after which if no data has been received from the client, sshd will send a message requesting a response from the client. |
| `sshd_compression` | `false` | Specifies whether compression is enabled. |
| `sshd_config_d_force_clear` | `false` | Clear pre-existing custom configurations in /etc/ssh/sshd_config.d |
| `sshd_config_force_replace` | `false` | Force replace configuration file `/etc/ssh/sshd_config`. |
| `sshd_config_template` | `"etc/ssh/sshd_config.j2"` | OpenSSH sshd_config template location. |
| `sshd_debian_banner` | `false` | Specifies whether the distribution-specified extra version suffix is included during initial protocol handshake. |
| `sshd_deny_groups` | `[]` | Login is disallowed for users whose primary group or supplementary group list matches one of the patterns. |
| `sshd_deny_users` | `[]` | Login is disallowed for users whose user name matches one of the patterns. |
| `sshd_disable_forwarding` | `true` when every individual forwarding option is disabled and no `sshd_match_*` rule mentions forwarding, `false` otherwise | Disables all forwarding, and overrides every other forwarding related directive, including the ones set inside a Match block. Requires OpenSSH 7.4 or later. Since `DisableForwarding` does not disable agent and X11 forwarding before OpenSSH 10.0 ([CVE-2025-32728](https://nvd.nist.gov/vuln/detail/CVE-2025-32728)), enabling this writes `GatewayPorts`, `PermitTunnel`, `AllowTcpForwarding`, `AllowAgentForwarding` and `X11Forwarding` as disabled as well, and the role fails if a `sshd_match_*` rule mentions forwarding. |
| `sshd_gateway_ports` | `false` | Specifies whether remote hosts are allowed to connect to ports forwarded for the client. |
| `sshd_gssapi_authentication` | `false` | Specifies whether user authentication based on GSSAPI is allowed. |
| `sshd_host_key_algorithms` | `["ssh-ed25519-cert-v01@openssh.com", "rsa-sha2-512-cert-v01@openssh.com", "ssh-ed25519", "ecdsa-sha2-nistp521-cert-v01@openssh.com", "ecdsa-sha2-nistp384-cert-v01@openssh.com", "ecdsa-sha2-nistp521", "ecdsa-sha2-nistp384", "rsa-sha2-512"]` | Specifies the host key algorithms that the server offers. Written to the sshd and ssh client configuration when `use_crypto_policies` is false, and always on the Debian OS family. |
| `sshd_host_keys_files` | `[]` | Specifies a file containing a private host key used by SSH. If empty `RSA`, `ECDSA`, and `ED25519` will be used, if supported by the installed sshd version. |
| `sshd_host_keys_group` | `"root"` | Owner group of the host keys. |
| `sshd_host_keys_mode` | `"0600"` | Host keys file mode. |
| `sshd_host_keys_owner` | `"root"` | Owner of the host keys. |
| `sshd_hostbased_authentication` | `false` | Specifies whether rhosts or /etc/hosts.equiv authentication together with successful public key client host authentication is allowed. |
| `sshd_ignore_rhosts` | `true` | Specifies that .rhosts and .shosts files will not be used in HostbasedAuthentication. |
| `sshd_ignore_user_known_hosts` | `true` | Specifies whether sshd should ignore the user's ~/.ssh/known_hosts during HostbasedAuthentication and use only the system-wide known hosts file /etc/ssh/known_hosts. |
| `sshd_kbd_interactive_authentication` | `false` | Specifies whether to allow keyboard-interactive authentication. |
| `sshd_kerberos_authentication` | `false` | Specifies whether the password provided by the user for PasswordAuthentication will be validated through the Kerberos KDC. |
| `sshd_kex_algorithms` | `["mlkem768x25519-sha256", "sntrup761x25519-sha512", "curve25519-sha256", "curve25519-sha256@libssh.org", "ecdh-sha2-nistp521", "ecdh-sha2-nistp384"]` | Specifies the available KEX (Key Exchange) algorithms. Written to the sshd and ssh client configuration when `use_crypto_policies` is false, and always on the Debian OS family. |
| `sshd_listen` | `["0.0.0.0"]` | Specifies the addresses sshd should listen on. |
| `sshd_log_level` | `"verbose"` | Gives the verbosity level that is used when logging messages from sshd. |
| `sshd_login_grace_time` | `20` | The server disconnects after this time if the user has not successfully logged in. |
| `sshd_macs` | `["hmac-sha2-512-etm@openssh.com", "hmac-sha2-256-etm@openssh.com", "hmac-sha2-512", "hmac-sha2-256"]` | Specifies the available MAC (Message Authentication Code) algorithms. Written to the sshd and ssh client configuration when `use_crypto_policies` is false, and always on the Debian OS family. |
| `sshd_match_addresses` | `[]` | Add a conditional block for addresses. Each entry needs `address` and `rules`, see [Match blocks](#match-blocks). |
| `sshd_match_groups` | `[]` | Add a conditional block for groups. Each entry needs `group` and `rules`, see [Match blocks](#match-blocks). |
| `sshd_match_local_ports` | `[]` | Add a conditional block for ports. Each entry needs `port` and `rules`, see [Match blocks](#match-blocks). |
| `sshd_match_users` | `[]` | Add a conditional block for users. Each entry needs `user` and `rules`, see [Match blocks](#match-blocks). |
| `sshd_max_auth_tries` | `3` | Specifies the maximum number of authentication attempts permitted per connection. |
| `sshd_max_sessions` | `3` | Specifies the maximum number of open sessions permitted per network connection. |
| `sshd_max_startups` | `"10:30:60"` | Specifies the maximum number of concurrent unauthenticated connections to the SSH daemon. |
| `sshd_per_source_max_startups` | `10` | Specifies the maximum number of unauthenticated connections permitted from any single source address, in line with the burst allowance of `sshd_max_startups`. Requires OpenSSH >= 9.8, ignored on older versions. |
| `sshd_per_source_penalties` | `"crash:90 authfail:5 noauth:1 grace-exceeded:10 max:600"` | Specifies the penalties applied to a source address for triggering sshd(8) connection abuse detection, such as crashing sshd or failing authentication. Requires OpenSSH >= 9.8, ignored on older versions. |
| `sshd_per_source_penalty_invaliduser` | `30` | Specifies the penalty in seconds for a source address attempting to log in as a nonexistent user, appended to `sshd_per_source_penalties` as `invaliduser`. Requires OpenSSH >= 10.3, ignored on older versions. |
| `sshd_per_source_penalty_exempt_list` | `[]` | Specifies a list of addresses, wildcards, or CIDR ranges exempted from `sshd_per_source_penalties`. Requires OpenSSH >= 9.8, ignored on older versions. |
| `sshd_password_authentication` | `false` | Specifies whether password authentication is allowed. |
| `sshd_permit_empty_passwords` | `false` | Specifies whether the server allows login to accounts with empty password strings. |
| `sshd_permit_root_login` | `false` | Specifies whether root can log in using ssh, if True then the option is set to prohibit-password. |
| `sshd_permit_tunnel` | `false` | Specifies whether tun device forwarding is allowed. |
| `sshd_permit_user_environment` | `false` | Specifies whether user environment variables are processed by sshd. |
| `sshd_ports` | `[22]` | Specifies the port number that sshd listens on. |
| `sshd_print_last_log` | `true` | Specifies whether sshd should print the last user login when a user logs in interactively. |
| `sshd_print_motd` | `false` | Specifies whether sshd should print /etc/motd when a user logs in interactively. |
| `sshd_print_pam_motd` | `false` | Specifies whether pam_motd should be enabled for sshd. |
| `sshd_rekey_limit` | `"512M 1h"` | Specifies the maximum amount of data that may be transmitted before the session key is renegotiated, optionally followed by a maximum amount of time. |
| `sshd_required_ecdsa_size` | `521` | Required ECDSA key size when generating new host keys. |
| `sshd_required_rsa_size` | `4096` | Required RSA key size when generating new host keys, and the default for `sshd_required_rsa_size_auth`. |
| `sshd_required_rsa_size_auth` | `"{{ sshd_required_rsa_size }}"` | Minimum RSA key size sshd and the ssh client accept, written as `RequiredRSASize` on OpenSSH 9.1 and later, whatever `use_crypto_policies` is set to. Applies to user keys, host keys and certificates, so users with smaller RSA keys can no longer log in. The client also rejects servers with smaller RSA keys, but a user's own ssh configuration can override this. OpenSSH defaults to 1024 bits when this is not set. Overrides a system crypto policy, so set it at least as high as any stricter minimum configured there. Must be at least 4096 and no larger than `sshd_required_rsa_size`, which is its default. |
| `sshd_sftp_chroot` | `true` | Specifies whether the SFTP subsystem should chroot users. |
| `sshd_sftp_chroot_dir` | `"%h"` | Specifies the pathname of a directory to chroot to after authentication. |
| `sshd_sftp_enabled` | `true` | Specifies whether the SFTP subsystem should be enabled. |
| `sshd_sftp_only_group` | `""` | Specifies the name of the group that will have access restricted to the sftp service only. |
| `sshd_sftp_subsystem` | `"internal-sftp -f LOCAL6 -l INFO"` | Specifies the SFTP subsystem to use. |
| `sshd_strict_modes` | `true` | Specifies whether sshd should check file modes and ownership of the user's files and home directory before accepting login. |
| `sshd_syslog_facility` | `"auth"` | Gives the facility code that is used when logging messages from sshd. |
| `sshd_tcp_keep_alive` | `false` | Specifies whether the system should send TCP keepalive messages to the other side. |
| `sshd_tmpfiles_template` | `"usr/lib/tmpfiles.d/ssh.conf.j2"` | OpenSSH tmpfiles template location. |
| `sshd_trusted_user_ca_keys_base64` | `""` | Public keys of trusted certificate authorities in base64 format. |
| `sshd_trusted_user_ca_keys_file` | `"/etc/ssh/trusted-user-ca-keys.pem"` | Specifies a file containing public keys of certificate authorities that are trusted to sign user certificates for authentication. |
| `sshd_update_moduli` | `false` | Specifies whether the moduli file should be updated. |
| `sshd_update_moduli_url` | `"https://raw.githubusercontent.com/konstruktoid/ssh-moduli/main/moduli"` | Specifies the URL to download the moduli file from. |
| `sshd_update_moduli_checksum` | `""` | Checksum of the moduli file, as "<algorithm>:<hash>". If set, a downloaded file that does not match is rejected. |
| `sshd_use_dns` | `false` | Specifies whether sshd should look up the remote host name, and to check that the resolved host name for the remote IP address maps back to the very same IP address. |
| `sshd_use_pam` | `true` | If true, this will enable PAM authentication. |
| `sshd_use_privilege_separation` | `"sandbox"` | Specifies whether sshd separates privileges by creating an unprivileged child process to deal with incoming network traffic. Only written for OpenSSH before 7.5. |
| `sshd_x11_forwarding` | `false` | Specifies whether X11 forwarding is permitted. |
| `use_crypto_policies` | `true` | If true, the role will use the system's crypto policy to determine which algorithms to use for ssh and sshd configuration. Ignored on the Debian OS family, which has no system crypto policy for sshd, so the role's algorithm lists are always written there. |

### Match blocks

Each entry in `sshd_match_addresses`, `sshd_match_groups`, `sshd_match_users` and
`sshd_match_local_ports` becomes one `Match` block, written in that order. `rules` is the list of
`sshd_config` directives in the block:

```yaml
sshd_match_addresses:
  - address: "192.0.2.0/24"
    rules:
      - "PasswordAuthentication no"
sshd_match_groups:
  - group: "sftpusers"
    rules:
      - "ForceCommand internal-sftp"
sshd_match_users:
  - user: "backup"
    rules:
      - "MaxSessions 1"
sshd_match_local_ports:
  - port: 2222
    rules:
      - "AuthenticationMethods publickey"
```

## Tasks

`tasks/main.yml` executes, in order:

1. Install OpenSSH server package
2. Get installed sshd version
3. Set ssh version as fact
4. Print SSH version fact
5. Assert that no Match rule conflicts with sshd_disable_forwarding
6. Assert that the RSA key size settings are consistent
7. Ensure privilege separation directories exist
8. Configure sshd using sshd_config.d
9. Stat sysconfig sshd configuration
10. Remove sshd system crypto policy
11. Get sshd Include config
12. Check if sshd_config.d exists
13. Clear pre-existing custom configurations in /etc/ssh/sshd_config.d
14. Search pre-existing custom configurations in /etc/ssh/sshd_config.d
15. Clear pre-existing custom configurations in /etc/ssh/sshd_config.d
16. Ensure /etc/ssh/sshd_config permissions
17. SSH moduli file
18. Stat moduli file
19. Update moduli file
20. Find DSA host files
21. Remove DSA host files
22. Set default for sshd_host_keys_files if not supplied
23. Generate SSH RSA keypair
24. Generate SSH ECDSA keypair
25. Generate SSH Ed25519 keypair
26. Set hostkeys according to openssh-version if openssh >= 5.3
27. Set hostkeys according to openssh-version if openssh >= 6.0
28. Set hostkeys according to openssh-version if openssh >= 6.5
29. Disable PAM dynamic MOTD
30. Check variable sshd_config_force_replace
31. Create trusted ca keys
32. Configure sshd
33. Configure sshd using sshd_config.d
34. Remove possible Subsystem duplicate
35. Stat sshd host keys
36. Set sshd host key permissions
37. Configure ssh
38. Check if ssh_config.d exists
39. Check if ssh client binary exists
40. Configure ssh client

## Handlers

- Restart ssh socket
- Restart ssh service
- Disable ssh service

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - konstruktoid.hardening.ssh
```

## Tags

`almalinux`, `cis`, `debian`, `disa`, `hardening`, `security`, `ssh`, `system`, `systemd`, `ubuntu`

## License

Apache-2.0
