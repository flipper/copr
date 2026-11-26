Name:           qmk-udev
Version:        0.1.23
Release:        1%{?dist}
Summary:        udev rules and helper for QMK keyboards

# qmk_id.c is GPL-2.0-or-later; the bundled nolibc headers it is statically
# built against are LGPL-2.1-only OR MIT.
License:        GPL-2.0-or-later AND (LGPL-2.1-only OR MIT)
URL:            https://github.com/qmk/qmk_udev
Source0:        %{url}/archive/v%{version}/qmk_udev-%{version}.tar.gz

# qmk_id.c only knows the seccomp audit arch for these targets.
ExclusiveArch:  x86_64 aarch64 riscv64

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  kernel-headers
BuildRequires:  systemd-rpm-macros

Requires:       systemd-udev

# Snapshot of tools/include/nolibc from the Linux kernel tree.
Provides:       bundled(nolibc)

# qmk_id is a freestanding static binary (-static -nostdlib against nolibc).
# The upstream Makefile pins its own CFLAGS without -g, so there is nothing to
# extract into a debuginfo package.
%global debug_package %{nil}

%description
udev rules that give the user logged in on the local seat access to QMK
keyboards and to the bootloaders used for flashing them.

Bootloaders are matched by USB vendor and product ID. Running keyboards are
identified by qmk_id, a small helper that udev runs to read the HID report
descriptor of each hidraw device and tag the QMK console, raw HID and XAP
endpoints.

%prep
%autosetup -n qmk_udev-%{version}

%build
# The distribution's hardening flags do not apply to a libc-less static
# binary, so keep them out of the link line and use the upstream flags as is.
unset LDFLAGS
%make_build CC=gcc

%install
rm -rf %{buildroot}

# 50-qmk.rules sorts before 73-seat-late.rules, which is where the uaccess tag
# is applied. qmk_id goes to /usr/lib/udev, where IMPORT{program} looks it up.
install -d %{buildroot}%{_udevrulesdir}
install -pm 0644 50-qmk.rules %{buildroot}%{_udevrulesdir}/50-qmk.rules
install -pm 0755 qmk_id %{buildroot}%{_prefix}/lib/udev/qmk_id

%check
make test CC=gcc

%post
if [ -S /run/udev/control ]; then
    /usr/bin/udevadm control --reload-rules || :
    /usr/bin/udevadm trigger --subsystem-match=hidraw --action=change || :
fi

%postun
if [ $1 -eq 0 ] && [ -S /run/udev/control ]; then
    /usr/bin/udevadm control --reload-rules || :
fi

%files
%doc README.md
%{_udevrulesdir}/50-qmk.rules
%{_prefix}/lib/udev/qmk_id

%changelog
* Thu Nov 26 2026 Flipper <contact@flipper.codes> - 0.1.23-1
- Initial release
