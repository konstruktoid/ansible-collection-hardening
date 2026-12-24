# sysctl

Applies kernel runtime hardening through sysctl: generic kernel, IPv4, and IPv6 network and memory-protection settings, with optional IPv6 disablement.

## Requirements

- Ansible-core >= 2.18

## Supported platforms

| Platform | Versions |
| --- | --- |
| Debian | trixie |
| EL | 10 |
| Ubuntu | resolute |

## Role variables

Defined in `roles/sysctl/defaults/main.yml`.

| Variable | Default | Description |
| --- | --- | --- |
| `disable_ipv6` | `false` | If True, disable IPv6 on the system. |
| `generic_sysctl_settings` | mapping, see below | Generic sysctl settings. |
| `ipv4_sysctl_settings` | mapping, see below | IPv4 sysctl settings. |
| `ipv6_disable_sysctl_settings` | mapping, see below | IPv6 sysctl settings to disable IPv6. |
| `ipv6_sysctl_settings` | mapping, see below | IPv6 sysctl settings. |
| `sysctl_ipv6_config_template` | `"etc/sysctl/sysctl.ipv6.conf.j2"` | IPv6 sysctl configuration template location. |
| `sysctl_main_config_template` | `"etc/sysctl/sysctl.main.conf.j2"` | main sysctl configuration template location. |
| `sysctl_net_ipv6_conf_accept_ra_rtr_pref` | `0` | If 0, the system does not accept IPv6 router preferences from router advertisements on the default interface. No value is written if no default interface is found. |
| `sysctl_conf_dir` | `""` | Sets the sysctl configuration directory. A value set here is honoured as-is, and is not overwritten by detection. If empty, the directory is `/usr/lib/sysctl.d` when `usr_lib_sysctl_d_dir` is True or when `/usr/lib/sysctl.d` exists, otherwise `/etc/sysctl.d`. |
| `usr_lib_sysctl_d_dir` | `false` | If True, use `/usr/lib/sysctl.d` as the sysctl configuration directory. If False, the directory is detected. Ignored if `sysctl_conf_dir` is set. |
| `sysctl_dev_tty_ldisc_autoload` | `0` | If 0, restrict loading TTY line disciplines to the CAP_SYS_MODULE capability. |
| `sysctl_io_uring_disabled` | `2` | Controls io_uring availability for unprivileged users (0 allowed, 1 restricted to CAP_SYS_ADMIN, 2 fully disabled). Only applied when the running kernel exposes `kernel.io_uring_disabled`. |

`generic_sysctl_settings` default value:

```yaml
fs.protected_fifos: 2
fs.protected_regular: 2
fs.protected_hardlinks: 1
fs.protected_symlinks: 1
fs.suid_dumpable: 0
kernel.core_pattern: '|/bin/false'
kernel.core_uses_pid: 1
kernel.dmesg_restrict: 1
kernel.kexec_load_disabled: 1
kernel.kptr_restrict: 2
kernel.panic: 60
kernel.panic_on_oops: 1
kernel.perf_event_paranoid: 4 # 2 on the RedHat OS family
kernel.randomize_va_space: 2
kernel.sysrq: 0
kernel.unprivileged_bpf_disabled: 1
kernel.unprivileged_userns_clone: 0
kernel.yama.ptrace_scope: 2
net.core.bpf_jit_harden: 2
net.mptcp.enabled: 0
user.max_user_namespaces: 0
```

`ipv4_sysctl_settings` default value:

```yaml
net.ipv4.conf.all.accept_redirects: 0
net.ipv4.conf.all.accept_source_route: 0
net.ipv4.conf.all.forwarding: 0
net.ipv4.conf.all.log_martians: 1
net.ipv4.conf.all.route_localnet: 0
net.ipv4.conf.all.rp_filter: 1
net.ipv4.conf.all.secure_redirects: 0
net.ipv4.conf.all.send_redirects: 0
net.ipv4.conf.all.shared_media: 1
net.ipv4.conf.default.accept_redirects: 0
net.ipv4.conf.default.accept_source_route: 0
net.ipv4.conf.default.forwarding: 0
net.ipv4.conf.default.log_martians: 1
net.ipv4.conf.default.rp_filter: 1
net.ipv4.conf.default.secure_redirects: 0
net.ipv4.conf.default.send_redirects: 0
net.ipv4.conf.default.shared_media: 1
net.ipv4.icmp_echo_ignore_broadcasts: 1
net.ipv4.icmp_ignore_bogus_error_responses: 1
net.ipv4.ip_forward: 0
net.ipv4.tcp_challenge_ack_limit: 2147483647
net.ipv4.tcp_invalid_ratelimit: 500
net.ipv4.tcp_max_syn_backlog: 20480
net.ipv4.tcp_rfc1337: 1
net.ipv4.tcp_syn_retries: 5
net.ipv4.tcp_synack_retries: 5
net.ipv4.tcp_syncookies: 1
net.ipv4.tcp_timestamps: 1
```

`ipv6_disable_sysctl_settings` default value:

```yaml
net.ipv6.conf.all.disable_ipv6: 1
net.ipv6.conf.default.disable_ipv6: 1
```

`ipv6_sysctl_settings` default value:

```yaml
net.ipv6.conf.all.accept_ra: 0
net.ipv6.conf.all.accept_redirects: 0
net.ipv6.conf.all.accept_source_route: 0
net.ipv6.conf.all.forwarding: 0
net.ipv6.conf.all.use_tempaddr: 2
net.ipv6.conf.default.accept_ra: 0
net.ipv6.conf.default.accept_ra_defrtr: 0
net.ipv6.conf.default.accept_ra_pinfo: 0
net.ipv6.conf.default.accept_ra_rtr_pref: 0
net.ipv6.conf.default.accept_redirects: 0
net.ipv6.conf.default.accept_source_route: 0
net.ipv6.conf.default.autoconf: 0
net.ipv6.conf.default.dad_transmits: 0
net.ipv6.conf.default.forwarding: 0
net.ipv6.conf.default.max_addresses: 1
net.ipv6.conf.default.router_solicitations: 0
net.ipv6.conf.default.use_tempaddr: 2
```

## Notes

The redirect settings (`accept_redirects`, `send_redirects`, `secure_redirects` and `shared_media`) are also
written for interfaces that already exist, with the value set for `net.ipv4.conf.default` or
`net.ipv6.conf.default`. The kernel does not apply `all` and `default` to them. An interface that does not forward
accepts an IPv4 redirect if either `all` or the interface allows it, one that forwards only if both do. For IPv6
only the value of the interface counts. To use another value for one interface, set its key, such as
`net.ipv6.conf.eth0.accept_redirects`, in a file of your own in `/etc/sysctl.d`. The mappings only accept the
keys listed above.

`net.ipv4.ip_forward` and `net.ipv4.conf.all.forwarding` are the same kernel setting, and the second one is applied
last. `net.ipv4.conf.default.forwarding` decides whether interfaces created later, such as container bridges,
forward packets. Set all three to `1` on hosts that forward IPv4 packets, such as routers and container hosts.

`secure_redirects: 0` follows the CIS Benchmarks. It only matters where redirects are accepted and `shared_media`
is `0`, and there `1` is the stricter value.

`net.mptcp.enabled: 0` stops applications from opening Multipath TCP sockets; programs that ask for
MPTCP, such as Go listeners, are expected to fall back to plain TCP. It removes the MPTCP listener
path used by the public exploit for CVE-2026-98432, but the advisories do not state that disabling
MPTCP mitigates that flaw, so a patched kernel is still required. The setting is per network
namespace and applies to the host namespace only; namespaces created later, such as those of
containers, start with the kernel default of `1`. Set `net.mptcp.enabled: 1` in
`generic_sysctl_settings` on hosts that use MPTCP.

`kernel.kexec_load_disabled: 1` stops root from loading a kernel image to start without going through the firmware
and boot loader. kdump and `systemctl kexec` can then not load or reload an image. An image loaded before the
setting is applied stays usable until the next reboot. The kernel does not accept `0`, so to allow kexec again,
remove the key from `generic_sysctl_settings` and reboot.

`kernel.perf_event_paranoid: 4` stops unprivileged users from using `perf_event_open()` at all. Level `2` lets every
user open events for their own processes, which exposes flaws such as CVE-2026-89791, CVE-2026-146294, CVE-2026-146299,
CVE-2026-157519 and CVE-2026-157615. The levels above `2` are patches in the distribution kernels:

| Level | Debian | Ubuntu | EL |
| --- | --- | --- | --- |
| `2` | Own processes only | Own processes only | Own processes only |
| `3` | Denied, the kernel default | Same as `2` | Same as `2` |
| `4` | Denied | Denied, the kernel default | Same as `2` |

EL keeps `2` because RHEL-10-701040 (RHEL 10 STIG V1R2) requires that value and a higher one adds no protection. An EL
host needs a patched kernel. An audit that requires exactly `2` on Debian or Ubuntu reports `4` as a finding. To let
users profile their own processes, set the key to `2` in `generic_sysctl_settings`.

## Tasks

`tasks/main.yml` executes, in order:

1. Resolve the sysctl configuration directory
2. Stat IPv6 status
3. Set IPv6 fact
4. Stat io_uring_disabled availability
5. Set io_uring fact
6. Ensure sysctl configuration dir has the correct permissions
7. Template the sysctl file with general sysctl hardening settings
8. Template sysctl file with IPv6 settings

## Handlers

- Restart sysctl

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - konstruktoid.hardening.sysctl
```

## Tags

`almalinux`, `cis`, `debian`, `disa`, `hardening`, `security`, `system`, `systemd`, `ubuntu`

## License

Apache-2.0
