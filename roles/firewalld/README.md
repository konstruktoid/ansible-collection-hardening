# firewalld

An Ansible role to manage firewalld default-deny zone rules.

## Requirements

- Ansible-core >= 2.18
- `ansible.posix` collection
- `community.general` collection

## Supported platforms

| Platform | Versions |
| --- | --- |
| EL | 10 |

## Role variables

Defined in `roles/firewalld/defaults/main.yml`.

| Variable | Default | Description |
| --- | --- | --- |
| `firewalld_zone` | `public` | The firewalld zone to set as default-deny and apply `firewalld_admin_net`/`firewalld_ports` to. |
| `firewalld_admin_net` | `[]` | Only the network(s) defined in `firewalld_admin_net` are allowed to connect to `firewalld_ports`. Must be set when `firewalld_ports` is not empty, the role fails otherwise. TCP rich rules in `firewalld_zone` for another source on a port in `firewalld_ports` are removed, if they only have a source address, a port, `accept` and an optional `limit`. Rules with other elements, such as `log`, are kept. Nothing is removed in containers. |
| `firewalld_ports` | `[22]` | Specifies the port number(s) that firewalld should accept incoming connections on. This is typically used for SSH (port 22) or other services you want to allow access to. |
| `firewalld_log_denied` | `unicast` | `firewall-cmd --set-log-denied` value. One of `all`, `unicast`, `broadcast`, `multicast` or `off`. |
| `firewalld_rate_limit` | `false` | If True, rate limiting is enabled for incoming administrator connections. |
| `firewalld_rate_limit_value` | `6/m` | The firewalld rich rule `limit value` applied when `firewalld_rate_limit` is True. |
| `firewalld_conntrack_sysctl_settings` | mapping, see below | Netfilter connection tracking sysctl settings, written in the order they are listed. The low IPv6 fragment threshold has to come before the high one, since the kernel rejects a low value above the high one. |

`firewalld_conntrack_sysctl_settings` default value:

```yaml
net.netfilter.nf_conntrack_max: 2000000
net.netfilter.nf_conntrack_tcp_loose: 0
net.netfilter.nf_conntrack_frag6_low_thresh: 0
net.netfilter.nf_conntrack_frag6_high_thresh: 0
```

## IPv6 fragments

The role sets `net.netfilter.nf_conntrack_frag6_low_thresh` and
`net.netfilter.nf_conntrack_frag6_high_thresh` to `0`. Connection tracking then drops every IPv6
fragment instead of reassembling it.

The reason is [CVE-2026-157642](https://www.cve.org/CVERecord?id=CVE-2026-157642), also known as
BunkerBuster. When an IPv6 extension header precedes the fragment header, a kernel without the fix can
store the wrong transport header position for the reassembled packet. The firewall and the TCP stack then
read different destination ports, and a remote host can reach a port that the firewall blocks. With the
high threshold at `0` the kernel drops the fragment before it gets to that code. The flaw is fixed in
Linux 6.6.166, 6.12.123, 6.18.69, 7.3.10 and 7.4. Distributions can backport the fix to other versions.

What to expect:

- Incoming and forwarded IPv6 packets that arrive in fragments are lost, for example large DNS replies
  over UDP and some VPN or tunnel traffic. TCP normally avoids fragments. IPv4 is not affected.
- The fragments are dropped before the firewall rules are evaluated, so they are not in the firewall log.
- The values only apply to the network namespace of the host. A container with its own network namespace
  keeps the kernel defaults for the rules inside it.

If a host needs fragmented IPv6 traffic, install a kernel with the fix and set only the high threshold to
the kernel default. Keep the low threshold at `0`: the kernel rejects a low value above the current high
one.

```yaml
firewalld_conntrack_sysctl_settings:
  net.netfilter.nf_conntrack_max: 2000000
  net.netfilter.nf_conntrack_tcp_loose: 0
  net.netfilter.nf_conntrack_frag6_low_thresh: 0
  net.netfilter.nf_conntrack_frag6_high_thresh: 4194304
```

A playbook that already overrides `firewalld_conntrack_sysctl_settings` replaces the whole
mapping, so add both keys to it, with the low threshold first.

## Differences from the `ufw` role

This role is the AlmaLinux/EL counterpart to the `ufw` role, but firewalld's
zone model differs from ufw's in a way that changes what can be mirrored:

- firewalld zones (and thus the `DROP` zone target this role sets) only
  filter traffic **arriving on interfaces bound to the zone** (INPUT/FORWARD).
  Locally-originated (OUTPUT) traffic is not filtered by a zone target, so
  unlike `ufw`, this role does **not** implement default-deny egress
  filtering — there is no `firewalld_outgoing_traffic` equivalent.
  Egress control in firewalld requires policy objects (`firewall-cmd
  --new-policy`), which `ansible.posix.firewalld` does not currently expose;
  adding that would mean managing state by hand with raw `firewall-cmd`
  calls, which was judged too fragile to take on here.
- Loopback traffic is never bound to a zone, so there is no equivalent of
  ufw's explicit "allow loopback in/out" rules.
- The administrator-network rich rule is always applied before the zone
  target is set to `DROP`, so a playbook run connecting over one of
  `firewalld_ports` cannot lock itself out mid-run.
- The zone's default services (e.g. `ssh`, `dhcpv6-client` in `public`) are
  always accepted regardless of the zone target, so this role removes
  whatever services are enabled on `firewalld_zone` by default. Otherwise
  they would bypass the administrator-network rich rule and allow SSH from
  anywhere, the same class of mistake `ufw`'s explicit allow-list avoids.

## Tasks

`tasks/main.yml` executes, in order:

1. Assert that an administrator network is set
2. Set sysctl configuration directory as fact
3. Stat /usr/lib/sysctl.d/ exists
4. Set sysctl fact
5. Determine sysctl configuration directory
6. Configure and enable firewalld
7. Install firewalld packages
8. Add the nf_conntrack module
9. Stat nf_conntrack_tcp_be_liberal
10. Enable nf_conntrack_tcp_be_liberal to keep connections alive
11. Enable and start the firewalld service
12. Get zone services enabled by default
13. Remove default zone services so only explicit rules control access
14. Get current log-denied setting
15. Set log-denied packets
16. Get permanent rich rules
17. Get runtime rich rules
18. Remove admin rich rules for networks no longer in firewalld_admin_net
19. Allow incoming from administrator networks
20. Set default zone target to DROP
21. Configure conntrack sysctl

## Handlers

- Reload firewalld
- Restart sysctl

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - role: konstruktoid.hardening.firewalld
      vars:
        firewalld_admin_net: ["192.0.2.0/24"]
```

## Tags

`almalinux`, `cis`, `disa`, `firewalld`, `hardening`, `security`, `system`, `systemd`

## License

Apache-2.0
