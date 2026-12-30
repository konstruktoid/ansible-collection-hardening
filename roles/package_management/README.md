# package_management

Role to manage configuration of APT and DNF.

Apply any role that adds a package repository before this one when `system_upgrade` is
enabled. `timesyncd` installs `epel-release` on the RedHat family, for example. A
repository added after the upgrade has run leaves its packages upgradable, so the next
run of this role reports changed again.

On the Debian family, APT download retries are disabled by default to mitigate
[CVE-2026-109518](https://ubuntu.com/security/CVE-2026-109518), so a transient download error
fails the run. This does not replace upgrading `apt`.

## Requirements

- Ansible-core >= 2.18

## Supported platforms

| Platform | Versions |
| --- | --- |
| Debian | trixie |
| EL | 10 |
| Ubuntu | resolute |

## Role variables

Defined in `roles/package_management/defaults/main.yml`.

| Variable | Default | Description |
| --- | --- | --- |
| `apt_options` | `['Acquire::AllowDowngradeToInsecureRepositories "0";', 'Acquire::AllowInsecureRepositories "0";', 'Acquire::AllowWeakRepositories "0";', 'Acquire::Check-Date "true";', 'Acquire::http::AllowRedirect "false";', 'Acquire::Retries "0";', 'APT::Get::AllowUnauthenticated "false";', 'APT::Get::AutomaticRemove "true";', 'APT::Install-Recommends "0";', 'APT::Install-Suggests "0";', 'APT::Periodic::AutocleanInterval "7";', 'APT::Sandbox::Seccomp "1";', 'Unattended-Upgrade::Remove-Unused-Dependencies "true";', 'Unattended-Upgrade::Remove-Unused-Kernel-Packages "true";']` | Options used to configure the APT suite of tools. `Acquire::Retries "0";` mitigates CVE-2026-109518, keep it in the list if you override this variable. |
| `package_management_https_sources` | `true` | If True, official Debian and Ubuntu archive URIs in the APT sources are changed from HTTP to HTTPS and `ca-certificates` is installed. Other mirrors and third-party repositories are not changed. On Ubuntu, the default APT mirrors of cloud-init, if it is installed, are changed too. Setting it to False later does not revert either change. |
| `apt_seccomp_broken_releases` | `['forky', 'trixie']` | Debian releases where APT's seccomp sandbox aborts the acquire methods, `E:Method file has died unexpectedly!`, and where `APT::Sandbox::Seccomp` therefore has to be left off. |
| `system_upgrade` | `true` | If True, then the installed packages will be upgraded to the latest version using `apt` or `dnf`. |

## Tasks

`tasks/main.yml` executes, in order:

1. Apt configuration and upgrades
2. Configure APT
3. Remove APT seccomp sandboxing on affected Debian releases
4. Use HTTPS for the official APT archives
5. Install ca-certificates
6. Find APT source files
7. Stat APT source files
8. Change official APT archive URIs to HTTPS
9. Stat cloud-init configuration directory
10. Use HTTPS for the default APT mirrors of cloud-init
11. Flush handlers
12. Run apt upgrade
13. Dnf configuration
14. Set yum.conf gpgcheck
15. Set yum.conf clean_requirements
16. Set yum.conf localpkg_gpgcheck
17. Set yum.conf repo_gpgcheck
18. Enable dnf repositories and upgrades
19. Stat PowerTools repository files
20. Enable the PowerTools repository
21. Update dnf cache
22. Run dnf upgrade

## Handlers

- Update apt cache
- Run apt-get autoremove
- Run apt-get clean
- Run dnf autoremove

## Example playbook

```yaml
- hosts: all
  become: true
  roles:
    - konstruktoid.hardening.package_management
```

## HTTPS archive sources

The role installs `ca-certificates` and changes the official APT archive sources to HTTPS by
default. If a caching proxy has
to read the traffic, disable this before the first run:

```yaml
- hosts: all
  become: true
  roles:
    - role: konstruktoid.hardening.package_management
      vars:
        package_management_https_sources: false
```

Setting the variable to `false` later does not change converted sources back to HTTP.

On Ubuntu, cloud-init writes the APT sources again on the first boot of a new instance, for example
one deployed from an image that this role has hardened, and its default mirrors use HTTP. Where
`/etc/cloud/cloud.cfg.d` exists, the role therefore writes `99-hardening-apt.cfg`, which replaces
`package_mirrors` under `system_info` with the official archives over HTTPS:

- cloud-init no longer selects a regional or cloud provider mirror by default, because the ones in its
  configuration use HTTP. An instance that can only reach such a mirror needs it in the user data,
  otherwise it cannot install or upgrade packages.
- Mirrors and other `apt` settings in the user data still apply. The role does not change their URIs,
  so use HTTPS there as well.
- Other changes made to the APT sources in the image, such as the enabled components, are still
  overwritten. To keep them, set `preserve_sources_list: true` under `apt` in the user data.
- `amd64` and `i386` use `archive.ubuntu.com` and `security.ubuntu.com`. Every other architecture,
  including `arm64`, uses `ports.ubuntu.com`.

The Debian cloud images already use HTTPS for these mirrors, so the role does not write the file there.
Setting `package_management_https_sources` to `false` later does not remove the file.

## Tags

`almalinux`, `apt`, `cis`, `debian`, `disa`, `hardening`, `security`, `system`, `ubuntu`, `yum`

## License

Apache-2.0
