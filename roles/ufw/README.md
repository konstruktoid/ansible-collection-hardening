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
| `conntrack_sysctl_settings` | mapping, see below | Netfilter connection tracking sysctl settings. |
| `disable_ipv6` | `false` | If True, IPv6 support is disabled. |
| `ufw_admin_net` | `[]` | Only the network(s) defined in `ufw_admin_net` are allowed to connect to `ufw_ports`. Must be set when `ufw_ports` is not empty, the role fails otherwise. Managed rules for removed networks or ports are deleted. |
| `ufw_ports` | `[22]` | The ports that hosts in `ufw_admin_net` may connect to, typically SSH. |
| `ufw_outgoing_traffic` | complex, see below | Allowed outgoing ports and protocols. |
| `ufw_rate_limit` | `false` | If True, connections from `ufw_admin_net` to `ufw_ports` are rate limited instead of allowed. No other incoming traffic is accepted. |

`conntrack_sysctl_settings` default value:

```yaml
net.netfilter.nf_conntrack_max: 2000000
net.netfilter.nf_conntrack_tcp_loose: 0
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

## Tasks

`tasks/main.yml` executes, in order:

1. Assert that an administrator network is set
2. Stat IPv6 status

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
