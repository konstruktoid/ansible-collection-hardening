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
| `misc_modules_blocklist` | `["act_pedit", "af_alg", "ah4", "ah6", "algif_aead", "algif_hash", "algif_rng", "algif_skcipher", "bluetooth", "bnep", "btusb", "can", "cpia2", "esp4", "esp6", "firewire-core", "floppy", "ksmbd", "n_hdlc", "net-pf-31", "nlmon", "pcspkr", "rxrpc", "soundcore", "thunderbolt", "usb-midi", "usb-storage", "uvcvideo", "v4l2_common"]` | Misc kernel modules to block and blacklist. |
| `net_modules_blocklist` | `["atm", "dccp", "ebt_snat", "pppoe", "sctp", "rds", "tipc", "tls"]` | Network kernel modules to block and blacklist. |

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
11. Rebuild the outdated initramfs images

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
