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

The modules are blocked because turning a radio off does not stop its driver from loading at the next boot, and because
the Wi-Fi code handles data from anyone within radio range. Flaws published on 2026-12-22 include CVE-2026-146313 and
CVE-2026-157681 in `cfg80211`, CVE-2026-157685 in `mac80211` and CVE-2026-146315 in the `brcmfmac` driver.

The modules are blacklisted and blocked in `/etc/modprobe.d/disablewireless.conf`. A Wi-Fi driver cannot load without
`cfg80211`, so its own name does not have to be listed.

The initramfs of every installed kernel is rebuilt when that file changes, or when an image is older than the file or,
on EL, missing. A rebuild that failed is repeated by the next run.

With `update_initramfs=no` in `/etc/initramfs-tools/update-initramfs.conf`, the images are not rebuilt and stay without
the new blocks. The role then reports a change and lists the kernels on every run, until the images are rebuilt by hand.
On Debian and Ubuntu a missing image is not recreated, because the kernel may be meant to boot without one. Use
`update-initramfs -c -k <version>` to create it.

Reboot the host after the first run. `cfg80211` can already be loaded, also on hosts without Wi-Fi hardware, and until
the reboot a Wi-Fi driver can then still load. On hosts with NetworkManager, the role also turns off the Wi-Fi and WWAN
radios and unloads the Wi-Fi drivers right away.

The role removes the network connection of a host that is managed over Wi-Fi. To allow Wi-Fi again:

1. Set `disable_wireless_modules_blocklist` to `[]` and run the role a last time, or remove
   `/etc/modprobe.d/disablewireless.conf` and rebuild the initramfs of every kernel.
2. Stop using the role, because it turns the radios off each time it runs.
3. On hosts with NetworkManager, turn the radios on with `nmcli radio all on`.
4. Reboot, or load the Wi-Fi driver.

WWAN modems and Bluetooth do not use these modules. The [`kernel_modules`](../kernel_modules/README.md) role blocks
Bluetooth.

## Tasks

`tasks/main.yml` executes, in order:

1. Ensure kmod is installed
2. Block wireless kernel modules
3. Find kernels without an initramfs that is newer than the wireless module configuration
4. Find the wireless module configuration
5. Find the installed kernel modules
6. Find the kernels and initramfs images
7. Rebuild the outdated initramfs images
8. Disable wireless interfaces
9. Ensure nmcli is available
10. Turn off and disable wireless interfaces
11. Check Wi-Fi radio state
12. Check WWAN radio state
13. Turn off wireless interfaces
14. Get kernel modules
15. Unload wireless kernel modules

## Handlers

- Rebuild initramfs for the wireless blocks on Debian
- Rebuild initramfs for the wireless blocks on RedHat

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
