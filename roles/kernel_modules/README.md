# kernel_modules

Kernel module blocklist/blacklist management for AlmaLinux, Debian and Ubuntu.

## Requirements

- Ansible-core >= 2.18

## Supported platforms

| Platform | Versions |
| --- | --- |
| Debian | trixie |
| EL | 10 |
| Ubuntu | resolute |

## Role variables

Defined in `roles/kernel_modules/defaults/main.yml`.

| Variable | Default | Description |
| --- | --- | --- |
| `fs_modules_blocklist` | `["cramfs", "freevxfs", "hfs", "hfsplus", "jffs2", "squashfs", "udf"]` | Filesystem kernel modules to block and blacklist. |
| `misc_modules_blocklist` | `["act_gate", "act_pedit", "af_alg", "ah4", "ah6", "algif_aead", "algif_hash", "algif_rng", "algif_skcipher", "bluetooth", "bnep", "btusb", "can", "cpia2", "esp4", "esp6", "firewire-core", "floppy", "ksmbd", "memstick", "n_hdlc", "net-pf-31", "nlmon", "pcspkr", "rxrpc", "sch_drr", "soundcore", "thunderbolt", "usb-midi", "usb-storage", "uvcvideo", "v4l2_common", "videodev"]` | Misc kernel modules to block and blacklist. |
| `net_modules_blocklist` | `["6lowpan", "amt", "atm", "dccp", "ebt_snat", "gtp", "ieee802154", "l2tp_core", "pppoe", "sctp", "rds", "tipc", "tls", "x25"]` | Network kernel modules to block and blacklist. |

## Notes

Every listed module is both blacklisted and blocked, so the feature it provides is unavailable on
the host. Among the defaults, `act_pedit` disables `tc` packet-editing actions, `ah4`, `ah6`, `esp4`
and `esp6` disable IPsec, `nlmon` disables netlink monitoring interfaces, and `pppoe` disables PPP
over Ethernet. `af_alg` and the `algif_*` modules disable the AF_ALG userspace crypto socket
interface, which some tools such as `iwd` and parts of `cryptsetup` use, `ebt_snat` disables the
ebtables SNAT target on bridges, and `tls` disables kernel TLS offload, used for example by nginx
or HAProxy with kTLS and by NFS over TLS (`tlshd`). `act_pedit` and `nlmon` are blocked because the
public ZDI-CAN-33367 root exploit depends on them; `ah6` and `pppoe` because of CVE-2026-80844
(DirtyAH6) and CVE-2026-68121 (PPPoEject); `af_alg` and the `algif_*` modules because of
CVE-2026-31431 (Copy Fail) and CVE-2025-39964; `ebt_snat` because of CVE-2026-53266; and `tls`
because of CVE-2025-39682. CVE-2025-39964, CVE-2025-39682 and CVE-2026-53266 are in the CISA Known
Exploited Vulnerabilities catalog.

`sch_drr` disables the Deficit Round Robin `tc` queueing discipline. It is blocked because the public exploit for the
`tc` qdisc re-grafting flaw disclosed on 2026-12-26, which had no CVE on 2026-12-30, needs it. The flaw is in the
shared qdisc code and not in `sch_drr`, so the block stops that exploit but is not a fix. The exploit also needs a user
namespace, which the `sysctl` role turns off by default. Hosts that allow user namespaces depend on a fixed kernel.

The following are blocked because of flaws published on 2026-12-22 and because few servers need them, not because of a
known exploit.

| Module | Disables | Reason |
| --- | --- | --- |
| `6lowpan`, `ieee802154` | IEEE 802.15.4 and 6LoWPAN networking | CVE-2026-146392, CVE-2026-146393, CVE-2026-146394, CVE-2026-156709, CVE-2026-156717 |
| `act_gate` | The `tc` gate action, used for time-sensitive networking | CVE-2026-146375 |
| `amt` | Automatic Multicast Tunneling | CVE-2026-157527, CVE-2026-157528, CVE-2026-157529, CVE-2026-157530 |
| `gtp` | GTP tunnels, used in mobile core networks | CVE-2026-157640 |
| `l2tp_core` | All L2TP tunnels, including L2TP/IPsec VPNs | CVE-2026-157461 |
| `memstick` | Memory Stick card readers | CVE-2026-146336, CVE-2026-146337, CVE-2026-146338, CVE-2026-146339, CVE-2026-146340 |
| `videodev` | All Video4Linux devices, and some touchpads and touchscreens, such as those that use `hid-rmi` | CVE-2026-146341, CVE-2026-146342, CVE-2026-146343, CVE-2026-157611, CVE-2026-157612 |
| `x25` | X.25 networking | CVE-2026-146374 |

Modules that depend on a blocked module cannot load either, for example `mac802154`, `l2tp_ppp` and `uvcvideo`. The
last three flaws listed for `videodev` are in the buffer code it shares with DVB. DVB devices can only reach that code
on kernels built with `CONFIG_DVB_MMAP`, which Ubuntu does not set. `v4l2_common` is part of `videodev` in the Ubuntu
kernel, so the name has no effect there.

An unprivileged user needs a user namespace to reach some of these flaws, such as CVE-2026-146375 and CVE-2026-156717.
The `sysctl` role turns user namespaces off by default. The blocks also protect hosts that allow them, for example for
rootless containers.

To keep a module available, set the list that contains it to a complete list that omits it.
Lists replace the defaults rather than merging with them. An empty list, `[]`, blocks nothing.

The `blacklist` files in `/etc/modprobe.d/` and the `install <module> /bin/true` lines in
`/etc/modprobe.d/blacklist-blocked.conf` are rewritten from the current lists on every run. A module
omitted from the lists can load again after the role has run. Lines added to `blacklist-blocked.conf`
by hand are removed.

The initramfs of every installed kernel is rebuilt when the files change, or when an image is older
than the files or, on EL, missing. A host that boots another kernel then does not load a blocked
module before the root file system is mounted, and a rebuild that failed is repeated by the next run.
This takes longer on hosts with many kernels.

With `update_initramfs=no` in `/etc/initramfs-tools/update-initramfs.conf`, the images are not rebuilt
and stay without the new blocks. The role then reports a change and lists the kernels on every run,
until the images are rebuilt by hand. On Debian and Ubuntu a missing image is not recreated, because
the kernel may be meant to boot without one. Use `update-initramfs -c -k <version>` to create it.

The rescue and kdump images, and images of removed kernels, are not rebuilt. dracut only copies
`/etc/modprobe.d` into host-only images, so in a generic image the blocks do not apply until the
root file system is mounted.

## Tasks

`tasks/main.yml` executes, in order:

1. Ensure kmod is installed
2. Write kernel module blacklist configuration
3. Blacklist kernel file system modules
4. Blacklist kernel network modules
5. Gather installed package facts
6. Set fact if usbguard is installed
7. Allow USB-prefixed kernel modules if USBGuard is used
8. Blacklist misc kernel modules
9. Block blacklisted kernel modules
10. Find kernels without an initramfs that is newer than the kernel module configuration
11. Find the kernel module configuration
12. Find the installed kernel modules
13. Find the kernels and initramfs images
14. Rebuild the outdated initramfs images

## Handlers

- Rebuild initramfs on Debian
- Rebuild initramfs on RedHat

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - konstruktoid.hardening.kernel_modules
```

## Tags

`almalinux`, `cis`, `debian`, `disa`, `hardening`, `security`, `system`, `systemd`, `ubuntu`

## License

Apache-2.0
