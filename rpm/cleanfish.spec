Name:       cleanfish

# Bundled Python modules are private to the app
%global __provides_exclude_from ^%{_datadir}/%{name}/.*$
%global __requires_exclude_from ^%{_datadir}/%{name}/.*$

Summary:    Status and control of Dreame robot vacuums
Version:    0.6.0
Release:    8
License:    MIT
URL:        https://github.com/hkirn/cleanfish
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
BuildRequires:  python3-base
BuildRequires:  make

# The last paragraph of the description is metadata for the SailfishOS:Chum store:
# https://github.com/sailfishos-chum/main/blob/main/Metadata.md (no empty lines)
%description
Unofficial Sailfish OS app for Dreame robot vacuums, not affiliated with Dreame.
Use at your own risk. Shows the status, a map and the remaining life of the parts,
starts, pauses and stops the cleaning, sets mode, suction and mop humidity. Set up
the robot in the Dreamehome app first. Tested with a Dreame L10s Ultra Gen 2, other
models may not work. Demo robots allow a try without an account.

%if 0%{?_chum}
Title: Cleanfish
Type: desktop-application
DeveloperName: Holger Kirn
Categories:
 - Utility
AIRating: V
AINote: Code written by Claude, tested by the developer on a phone and a real robot
Custom:
  Repo: https://github.com/hkirn/cleanfish
PackageIcon: https://github.com/hkirn/cleanfish/raw/master/icons/172x172/cleanfish.png
Screenshots:
 - https://github.com/hkirn/cleanfish/raw/master/screenshots/main.jpg
 - https://github.com/hkirn/cleanfish/raw/master/screenshots/map.jpg
 - https://github.com/hkirn/cleanfish/raw/master/screenshots/maintenance.jpg
Links:
  Homepage: https://github.com/hkirn/cleanfish
  Help: https://github.com/hkirn/cleanfish#readme
  Bugtracker: https://github.com/hkirn/cleanfish/issues
%endif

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

%install
SRC=%{_sourcedir}/..
[ -d "$SRC/tools" ] || SRC=$PWD
%qmake5_install

VENDOR=%{buildroot}%{_datadir}/%{name}/python/vendor
install -Dm644 "$SRC"/LICENSE %{buildroot}%{_datadir}/licenses/%{name}/LICENSE
# again for the page in the app, Sailjail hides the other one
install -Dm644 "$SRC"/LICENSE %{buildroot}%{_datadir}/%{name}/LICENSE

# license texts of the library, which does not come as wheel
CLIENT="$SRC"/third_party/python-dreame-client
CLIENT_VERSION=$(sed -n 's/^__version__ = "\(.*\)"/\1/p' "$CLIENT"/src/dreame_client/__init__.py)
python3 "$SRC"/tools/collect_licenses.py add "$VENDOR"/LICENSES \
    python-dreame-client "$CLIENT_VERSION" MIT https://github.com/hkirn/python-dreame-client \
    "$CLIENT"/LICENSE
# the original project, parts of it are in the library; own entry in the app
ORIGINAL_VERSION=$(sed -n '1s/.* dreame-vacuum v\([0-9.]*[0-9]\)\.*$/\1/p' "$CLIENT"/src/dreame_client/codes.py)
[ -n "$ORIGINAL_VERSION" ] || { echo "Version of dreame-vacuum not found" >&2; exit 1; }
python3 "$SRC"/tools/collect_licenses.py add "$VENDOR"/LICENSES \
    "dreame-vacuum (Tasshack)" "$ORIGINAL_VERSION" MIT https://github.com/Tasshack/dreame-vacuum \
    "$CLIENT"/licenses/dreame-vacuum.LICENSE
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
