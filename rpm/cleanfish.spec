Name:       cleanfish

# Bundled Python modules (incl. pycryptodome .so files) are private to the app
%global __provides_exclude_from ^%{_datadir}/%{name}/.*$
%global __requires_exclude_from ^%{_datadir}/%{name}/.*$

Summary:    Status and control of Dreame robot vacuums
Version:    0.2.0
Release:    1
License:    MIT
Source0:    %{name}-%{version}.tar.bz2
Requires:   sailfishsilica-qt5 >= 0.10.9
Requires:   libsailfishapp-launcher
Requires:   pyotherside-qml-plugin-python3-qt5
Requires:   python3-base
# protected storage of the login
Requires:   libsailfishsecretscrypto
Requires:   sailfishsecretsdaemon
Requires:   sailfishsecretsdaemon-secretsplugins-default
Requires:   sailfishsecretsdaemon-cryptoplugins-default
BuildRequires:  pkgconfig(sailfishapp) >= 1.0.2
BuildRequires:  pkgconfig(Qt5Core)
BuildRequires:  pkgconfig(Qt5Qml)
BuildRequires:  pkgconfig(Qt5Quick)
BuildRequires:  qt5-qttools-linguist
BuildRequires:  desktop-file-utils
BuildRequires:  python3-devel
BuildRequires:  python3-setuptools
BuildRequires:  gcc
BuildRequires:  make

%description
Unofficial Sailfish OS app for Dreame robot vacuums, not affiliated with Dreame.
Shows status and consumables, sets cleaning mode and suction, starts, pauses and stops the cleaning, sends the robot to
its station and locates it. Demo robots allow a try without an account.

%prep
%setup -q -n %{name}-%{version}

%build
# root of the sources: next to rpm/ with sfdk, else the unpacked tarball
SRC=%{_sourcedir}/..
[ -d "$SRC/tools" ] || SRC=$PWD
if [ ! -f "$SRC"/third_party/python-dreame-client/src/dreame_client/__init__.py ]; then
    echo "Submodule missing: git submodule update --init (without --recursive)" >&2
    exit 1
fi
%qmake5
%make_build

# pycryptodome (C extension) is compiled for the target from the vendored sdist
rm -rf pycryptodome-build && mkdir pycryptodome-build
tar -xzf "$SRC"/third_party/pycryptodome-*.tar.gz -C pycryptodome-build --strip-components=1
cd pycryptodome-build
python3 setup.py build --build-lib "$PWD/lib"
cd ..

%install
SRC=%{_sourcedir}/..
[ -d "$SRC/tools" ] || SRC=$PWD
%qmake5_install

VENDOR=%{buildroot}%{_datadir}/%{name}/python/vendor
cp -a pycryptodome-build/lib/Crypto "$VENDOR"/
install -Dm644 "$SRC"/LICENSE %{buildroot}%{_datadir}/licenses/%{name}/LICENSE

# license texts of the code that does not come as wheel
CRYPTO_VERSION=$(sed -n 's/^Version: *//p' pycryptodome-build/PKG-INFO | head -n 1)
python3 "$SRC"/tools/collect_licenses.py add "$VENDOR"/LICENSES \
    pycryptodome "$CRYPTO_VERSION" "BSD-2-Clause AND Unlicense" https://www.pycryptodome.org \
    pycryptodome-build/LICENSE.rst pycryptodome-build/AUTHORS.rst \
    pycryptodome-build/Doc/LEGAL/copy/LICENSE.libtom \
    pycryptodome-build/Doc/LEGAL/copy/LICENSE.orig \
    pycryptodome-build/Doc/LEGAL/copy/LICENSE.python-2.2
CLIENT="$SRC"/third_party/python-dreame-client
CLIENT_VERSION=$(sed -n 's/^__version__ = "\(.*\)"/\1/p' "$CLIENT"/src/dreame_client/__init__.py)
python3 "$SRC"/tools/collect_licenses.py add "$VENDOR"/LICENSES \
    python-dreame-client "$CLIENT_VERSION" MIT https://github.com/hkirn/python-dreame-client \
    "$CLIENT"/LICENSE "$CLIENT"/licenses/dreame-vacuum.LICENSE
find %{buildroot}%{_datadir}/%{name}/python -type d \( -name SelfTest -o -name __pycache__ \) \
    -prune -exec rm -rf {} +

desktop-file-install --delete-original \
  --dir %{buildroot}%{_datadir}/applications \
  %{buildroot}%{_datadir}/applications/*.desktop

%files
%defattr(-,root,root,-)
%{_datadir}/licenses/%{name}
%{_datadir}/%{name}
%{_datadir}/applications/%{name}.desktop
%{_datadir}/icons/hicolor/*/apps/%{name}.png
