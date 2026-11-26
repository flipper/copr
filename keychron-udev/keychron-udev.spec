Name:           keychron-udev
Version:        1.0
Release:        1%{?dist}
Summary:        udev rules for Keychron keyboards and mice

License:        MIT
URL:            https://github.com/flipper/copr
Source0:        70-keychron.rules

BuildArch:      noarch

BuildRequires:  systemd-rpm-macros

Requires:       systemd-udev

%description
udev rules that give the user logged in on the local seat access to Keychron
keyboards and mice, so that VIA and Keychron Launcher can configure them, and
to the STM32 DFU bootloader used for flashing Keychron firmware.

%prep

%build

%install
rm -rf %{buildroot}

# Must sort before 73-seat-late.rules, which is where the uaccess tag is applied.
install -d %{buildroot}%{_udevrulesdir}
install -pm 0644 %{SOURCE0} %{buildroot}%{_udevrulesdir}/70-keychron.rules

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
%{_udevrulesdir}/70-keychron.rules

%changelog
* Thu Nov 26 2026 Flipper <contact@flipper.codes> - 1.0-1
- Initial release
