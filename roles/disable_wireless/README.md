# disable_wireless

Block wireless kernel modules and disable wireless interfaces on AlmaLinux, Debian, and Ubuntu systems.

## Requirements

- Ansible-core >= 2.18
- `community.general` collection

## Supported platforms

| Platform | Versions |
| --- | --- |
| Debian | trixie |
| EL | 10 |
| Ubuntu | resolute |

## Role variables

Defined in `roles/disable_wireless/defaults/main.yml`.

| Variable | Default | Description |
| --- | --- | --- |
| `disable_wireless_modules_blocklist` | `["cfg80211", "mac80211"]` | Wireless kernel modules to block and blacklist. Every Wi-Fi driver needs `cfg80211`. |

## Notes

The modules are blacklisted and blocked in `/etc/modprobe.d/disablewireless.conf`, and the initramfs is rebuilt when
that file changes. A Wi-Fi driver cannot load without `cfg80211`, so its own name does not have to be listed. Drivers
that are already loaded stay loaded until the next reboot, unless NetworkManager is installed. The role then also
turns off the Wi-Fi and WWAN radios and unloads the Wi-Fi drivers.

The role removes the network connection of a host that is managed over Wi-Fi. To allow Wi-Fi again, set
`disable_wireless_modules_blocklist` to `[]`, run the role, and turn the radios on with `nmcli radio all on`, or
remove `/etc/modprobe.d/disablewireless.conf` and rebuild the initramfs.

WWAN modems and Bluetooth do not use these modules. The [`kernel_modules`](../kernel_modules/README.md) role blocks
Bluetooth.

## Tasks

`tasks/main.yml` executes, in order:

1. Ensure kmod is installed
2. Block wireless kernel modules
3. Disable wireless interfaces
4. Ensure nmcli is available
5. Turn off and disable wireless interfaces
6. Check Wi-Fi radio state
7. Check WWAN radio state
8. Turn off wireless interfaces
9. Get kernel modules
10. Unload wireless kernel modules

## Handlers

- Rebuild initramfs on Debian
- Rebuild initramfs on RedHat

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - konstruktoid.hardening.disable_wireless
```

## Tags

`almalinux`, `cis`, `debian`, `disa`, `hardening`, `security`, `system`, `systemd`, `ubuntu`

## License

Apache-2.0
