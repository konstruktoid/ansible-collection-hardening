# ufw

An Ansible role to manage UFW (Uncomplicated Firewall) rules.

## Requirements

- Ansible-core >= 2.18
- `ansible.posix` collection
- `community.general` collection

## Supported platforms

| Platform | Versions |
| --- | --- |
| Debian | trixie |
| EL | 10 |
| Ubuntu | resolute |

## Role variables

Defined in `roles/ufw/defaults/main.yml`.

| Variable | Default | Description |
| --- | --- | --- |
| `conntrack_sysctl_settings` | mapping, see below | Netfilter connection tracking sysctl settings, written in the order they are listed. The low IPv6 fragment threshold has to come before the high one, since the kernel rejects a low value above the high one. |
| `disable_ipv6` | `false` | If True, IPv6 support is disabled. |
| `ufw_admin_net` | `[]` | Only the network(s) defined in `ufw_admin_net` are allowed to connect to `ufw_ports`. Must be set when `ufw_ports` is not empty, the role fails otherwise. Managed rules for removed networks or ports are deleted. |
| `ufw_ports` | `[22]` | The ports that hosts in `ufw_admin_net` may connect to, typically SSH. |
| `ufw_outgoing_traffic` | complex, see below | Allowed outgoing ports and protocols. Each entry is a port number, or a mapping with `port` and an optional `proto`. Without `proto` the rule covers both TCP and UDP. |
| `ufw_rate_limit` | `false` | If True, connections from `ufw_admin_net` to `ufw_ports` are rate limited instead of allowed. No other incoming traffic is accepted. |

`conntrack_sysctl_settings` default value:

```yaml
net.netfilter.nf_conntrack_max: 2000000
net.netfilter.nf_conntrack_tcp_loose: 0
net.netfilter.nf_conntrack_frag6_low_thresh: 0
net.netfilter.nf_conntrack_frag6_high_thresh: 0
```

`ufw_outgoing_traffic` default value:

```yaml
- port: 22
  proto: tcp
- 53
- port: 80
  proto: tcp
- port: 123
  proto: udp
- port: 443
  proto: tcp
- 853
- port: 4460
  proto: tcp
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
conntrack_sysctl_settings:
  net.netfilter.nf_conntrack_max: 2000000
  net.netfilter.nf_conntrack_tcp_loose: 0
  net.netfilter.nf_conntrack_frag6_low_thresh: 0
  net.netfilter.nf_conntrack_frag6_high_thresh: 4194304
```

A playbook that already overrides `conntrack_sysctl_settings` replaces the whole
mapping, so add both keys to it, with the low threshold first.

## Tasks

`tasks/main.yml` executes, in order:

1. Assert that an administrator network is set
2. Stat IPv6 status
3. Set IPv6 fact
4. Install epel-release on RedHat family
5. Set sysctl configuration directory as fact
6. Stat /usr/lib/sysctl.d/ exists
7. Set sysctl fact
8. Determine sysctl configuration directory
9. Install additional kernel modules
10. Add the nf_conntrack module
11. Stat nf_conntrack_tcp_be_liberal
12. Enable nf_conntrack_tcp_be_liberal to keep connections alive
13. Debian family UFW installation
14. RedHat family UFW installation
15. Get available physical interfaces
16. Set UFW IPT_SYSCTL
17. Get UFW status
18. Enable UFW and set default deny
19. Allow incoming from administrator networks
20. Set default deny
21. Enable and start the UFW service
22. Stat UFW rules
23. Create UFW rules
24. Remove interface-wide limit rule from physical interfaces
25. Allow outgoing specified ports
26. Deny IPv4 loopback network traffic
27. Deny IPv6 loopback network traffic
28. Allow loopback traffic in
29. Allow loopback traffic out
30. Delete unmanaged UFW rules
31. Configure conntrack sysctl
32. Get UFW rules after applying the configuration
33. Delete admin rules no longer in ufw_admin_net or ufw_ports

## Handlers

- Restart sysctl

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - role: konstruktoid.hardening.ufw
      vars:
        ufw_admin_net: ["192.0.2.0/24"]
```

## Tags

`almalinux`, `cis`, `debian`, `disa`, `hardening`, `security`, `ubuntu`, `ufw`

## License

Apache-2.0
