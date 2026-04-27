Name:           tuned
Version:        2.25.1
Release:        1%{?dist}
Summary:        System performance optimization
Summary(ru):    Оптимизация производительности системы
License:        GPL-2.0-or-later AND CC-BY-SA-3.0
URL:            https://github.com/redhat-performance/tuned
Source0:        https://github.com/redhat-performance/tuned/archive/refs/tags/v%{version}.tar.gz

Patch4:         0001-realtime-Modify-hung_task-detection-param.patch
Patch5:         0001-tuned-don-t-verify-irq-0-on-x86_64.patch
Patch7:         0001-add-support-for-sched-kernel-cmdline-parameter.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  systemd-devel

Requires:       dbus-python3
Requires:       ethtool
Requires:       gawk
Requires:       irqbalance
Requires:       linux-python3-perf
Requires:       polkit
Requires:       python3-configobj
Requires:       python3-dbus
Requires:       python3-decorator
Requires:       python3-ethtool
Requires:       python3-linux-procfs
Requires:       python3-pygobject
Requires:       python3-pyudev
Requires:       python3-schedutils
Requires:       systemd
Requires:       virt-what
Requires(post): psmisc

%if 0%{?with_check}
BuildRequires:  curl-devel
BuildRequires:  dbus-python3
BuildRequires:  python3-configobj
BuildRequires:  python3-decorator
BuildRequires:  python3-pip
BuildRequires:  python3-pygobject
BuildRequires:  python3-pyudev
%endif

%description
Tuned is a tool for dynamic system tuning based on current workload and hardware.
It can optimize performance and power consumption by automatically applying
tuning profiles for different scenarios. Tuned includes many predefined profiles
and also supports custom profiles.

%description -l ru
Tuned — инструмент для динамической настройки параметров системы в зависимости от
текущей нагрузки и аппаратного обеспечения. Он позволяет оптимизировать
производительность и энергопотребление, автоматически применяя профили настроек
для различных сценариев использования. Tuned поддерживает множество
предустановленных профилей и позволяет создавать пользовательские профили.

%package        utils-systemtap
Summary:        SystemTap utilities for system performance tuning
Summary(ru):    Утилиты SystemTap для настройки производительности системы
Requires:       %{name} = %{version}-%{release}
Requires:       systemtap

%description -n %{name}-utils-systemtap
This subpackage contains SystemTap utilities used for monitoring and tuning
system performance.

%description -l ru -n %{name}-utils-systemtap
Подпакет содержит утилиты SystemTap, используемые для мониторинга и настройки
производительности системы.

%prep
%autosetup -p1

%build
# RU: Демон tuned написан на Python — отдельных сборочных артефактов не требуется.
# EN: The tuned daemon is written in Python — no separate build artifacts are required.
#
# RU: Комментируем строку с desktop-file-install.
# EN: Comment out the desktop-file-install invocation.
sed -i 's|^\(\s*\)desktop-file-install|\1#desktop-file-install|' Makefile

%install
%make_install %{?_smp_mflags}

# RU: Условная поддержка grub2: tuned — noarch, поэтому переносим скрипт из /etc в /usr/share.
# EN: Conditional grub2 support: tuned is noarch, so move the script from /etc to /usr/share.
mkdir -p %{buildroot}%{_datadir}/tuned/grub2
mv %{buildroot}%{_sysconfdir}/grub.d/00_tuned %{buildroot}%{_datadir}/tuned/grub2/00_tuned
rmdir %{buildroot}%{_sysconfdir}/grub.d

mkdir -p %{buildroot}%{_localstatedir}/lib/tuned \
         %{buildroot}%{_sysconfdir}/modprobe.d
touch %{buildroot}%{_sysconfdir}/modprobe.d/kvm.rt.tuned.conf

# RU: Удаляем powertop2tuned, так как powertop отсутствует.
# EN: Remove powertop2tuned because powertop is not available.
rm -f %{buildroot}%{_bindir}/powertop2tuned

%if 0%{?with_check}
%check
# RU: ВНИМАНИЕ: pip-установка может требовать сеть; используйте опцию сборки with_check только в подходящей среде.
# EN: WARNING: pip installation may require network; enable with_check only in a suitable environment.
pip3 install unittest2
make test %{?_smp_mflags}
%endif

%post
# RU: После установки правил D-Bus демон не перечитывает их автоматически, из-за чего старт может завершиться ошибкой.
# RU: Перечитываем конфигурацию посылкой SIGHUP.
# EN: After installing D-Bus config rules, the daemon does not reload them automatically and service start may fail.
# EN: Reload configuration by sending SIGHUP.
if [ $1 = 1 ] ; then
  %{_bindir}/killall -HUP dbus-daemon 2>&1 > /dev/null
fi
%systemd_post tuned.service

%preun
%systemd_preun tuned.service

%postun
%systemd_postun_with_restart tuned.service

%files
%defattr(-,root,root,-)
%license COPYING
%doc AUTHORS README.md
%{python3_sitelib}/tuned
%{_sbindir}/tuned
%{_sbindir}/tuned-adm
%{_libexecdir}/tuned
%{_sysconfdir}/tuned/active_profile
%config(noreplace) %{_sysconfdir}/modprobe.d/kvm.rt.tuned.conf
%config(noreplace) %{_sysconfdir}/tuned/tuned-main.conf
%{_datadir}/dbus-1/system.d/com.redhat.tuned.conf
%config(noreplace) %{_sysconfdir}/modprobe.d/tuned.conf
# %{config(noreplace) /boot/tuned.cfg}
%exclude %{_datadir}/applications/tuned-gui.desktop
%config(noreplace) %{_sysconfdir}/tuned/
%{_libdir}/tmpfiles.d
%{_unitdir}/tuned.service
%dir %{_localstatedir}/log/tuned
%dir %{_sysconfdir}/tuned
%dir %{_localstatedir}/lib/tuned
%{_mandir}/man5/tuned*
%{_mandir}/man8/tuned*
%{_datadir}/tuned/grub2
%{_libdir}/tuned/
%{_datadir}/doc
%exclude %{_datadir}/icons/hicolor/scalable/apps/tuned.svg
%{_datadir}/man/man7/*
%{_datadir}/polkit-1/actions/com.redhat.tuned.policy
%{_datadir}/bash-completion/completions/tuned-adm
%exclude %{_datadir}/tuned/ui/tuned-gui.glade
%exclude %{_sbindir}/tuned-gui
%exclude %{_libdir}/kernel/install.d/92-tuned.install

%files -n %{name}-utils-systemtap
%defattr(-,root,root,-)
%license COPYING
%doc doc/README.utils doc/README.scomes
%{_sbindir}/varnetload
%{_sbindir}/netdevstat
%{_sbindir}/diskdevstat
%{_sbindir}/scomes
%{_mandir}/man8/varnetload.*
%{_mandir}/man8/netdevstat.*
%{_mandir}/man8/diskdevstat.*
%{_mandir}/man8/scomes.*

%changelog
* Sat Jan 10 2026 NiceOS Team <niceos@ncsgp.ru> - 2.25.1-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
