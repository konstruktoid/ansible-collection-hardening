# kernel

Hardens the kernel through boot-time parameters: configures virtual syscalls (vsyscall), clearing of freed memory, page poisoning, kernel page-table isolation, SLUB debug poisoning, and kernel lockdown mode, using GRUB or grubby depending on the platform.

## Requirements

- Ansible-core >= 2.18

## Supported platforms

| Platform | Versions |
| --- | --- |
| Debian | trixie |
| EL | 10 |
| Ubuntu | resolute |

## Role variables

Defined in `roles/kernel/defaults/main.yml`.

| Variable | Default | Description |
| --- | --- | --- |
| `allow_virtual_system_calls` | `false` | Allow virtual system calls (vsyscall). False sets vsyscall=none, the strictest option; some very old glibc/binary-only software may need emulate instead. |
| `enable_page_poisoning` | `false` | Enable kernel page poisoning. It makes the kernel ignore init_on_free and init_on_alloc, see [Notes](#notes). |
| `kernel_init_on_free` | `true` | Clear freed pages and heap objects (init_on_free). Has no effect while page poisoning is enabled. |
| `kernel_lockdown` | `"confidentiality"` | Configures kernel_lockdown. confidentiality is the strictest mode. |
| `page_table_isolation` | `true` | Enable page table isolation (PTI). |
| `slub_debugger_poisoning` | `false` | Enable SLUB debugger poisoning. It makes the kernel print unhashed addresses, see [Notes](#notes). When `false`, the role removes the `slub_debug=P` that earlier releases configured. |

## Notes

`init_on_free=1` makes the kernel clear pages and heap objects when they are freed. The two older settings
conflict with it:

- `page_poison=1` makes the kernel ignore `init_on_free` and `init_on_alloc`. With both
  `enable_page_poisoning` and `kernel_init_on_free` set to `true`, freed heap objects are not cleared.
- `slub_debug=P` turns off the hashing of kernel addresses, so they can be read in the kernel log. The kernel
  then logs "This system shows unhashed kernel memory addresses" at boot.

The RHEL 10 STIG requires both `init_on_free=1` (RHEL-10-701010) and `page_poison=1` (RHEL-10-701000). Set
`enable_page_poisoning: true` if a scanner has to find both arguments, and note that `init_on_free=1` is then
present but not active.

## Tasks

`tasks/main.yml` executes, in order:

1. Configure Kernel parameters
2. Configure virtual system calls
3. Configure virtual system calls using grubby
4. Configure page poisoning
5. Configure page poisoning using grubby
6. Configure page table isolation
7. Configure page table isolation using grubby
8. Configure clearing of freed memory
9. Configure clearing of freed memory using grubby
10. Configure SLUB debugger poisoning
11. Configure SLUB debugger poisoning using grubby
12. Remove SLUB debugger poisoning
13. Remove SLUB debugger poisoning using grubby
14. Get kernel command lines
15. Remove slub_debug=P from the kernel command lines
16. Configure kernel lockdown
17. Set kernel lockdown mode as fact
18. Configure kernel lockdown mode
19. Configure kernel lockdown mode using grubby

## Handlers

- Update GRUB

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - konstruktoid.hardening.kernel
```

## Tags

`almalinux`, `cis`, `debian`, `disa`, `hardening`, `kernel`, `security`, `system`, `systemd`, `ubuntu`

## License

Apache-2.0
