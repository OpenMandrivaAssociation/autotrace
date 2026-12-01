%define	major		3
%define oldlibname	%mklibname autotrace 3
%define	libname		%mklibname autotrace
%define	develname	%mklibname autotrace -d
%define _disable_lto 1
%define _disable_rebuild_configure 1

Summary:	Program for converting bitmap to vector graphics
Name:		autotrace
Version:	0.31.14
Release:	1
Group:		Publishing
License:	GPLv2+ and LGPLv2+
URL:		https://autotrace.sourceforge.net
Source0:	https://github.com/autotrace/autotrace/archive/refs/tags/%{version}.tar.gz
BuildRequires:	libtool-base
BuildRequires:	slibtool
BuildRequires:	pstoedit-devel
BuildRequires:	graphicsmagick-devel
BuildRequires:	pkgconfig(expat)
BuildRequires:	pkgconfig(libpng)
BuildRequires:	pkgconfig(glib-2.0)
BuildRequires:	pkgconfig(gmodule-2.0)
BuildRequires:	pkgconfig(gthread-2.0)
BuildRequires:	pkgconfig(gobject-2.0)
BuildRequires:	intltool
BuildRequires:	gettext-devel
BuildRequires:	glib-gettextize
BuildRequires:	autoconf
BuildRequires:	automake
BuildRequires:	libtool
BuildRequires:	make
BuildRequires:	locales-extra-charsets
# (Abel) doesn't work with newer libming
#BuildConflicts:	libming-devel
Provides:	fonttracer
Requires:	%{libname} = %{version}

%description
Autotrace is a program for converting bitmap to vector graphics. Supported
formats:
- input formats: BMP, TGA, PNM, PPM, PGM, PBM and those supported by
  ImageMagick;
- export formats: Postscript, svg, xfig, pstoedit, emf, dxf, cgm,
  mif, p2e and sk.

%package -n	%{libname}
Summary:	Autotrace libraries
Group:		System/Libraries
%rename %{oldlibname}

%description -n	%{libname}
This package contains the libraries needed to run programs dynamically
linked with autotrace libraries.

%package -n	%{develname}
Summary:		Static libraries and header files for autotrace development
Group:		Development/C
Provides:	lib%{name}-devel = %{version}-%{release}
Provides:	%{name}-devel = %{version}-%{release}
Requires:	%{libname} = %{version}
Obsoletes:	%{name}-devel < %{version}-%{release}
Obsoletes:	%{_lib}autotrace4-devel < %{version}-%{release}

%description -n %{develname}
This package contains the static libraries and header files for
developing applications based on autotrace.

%prep
%autosetup -p1
./autogen.sh

%build
%configure
%make_build

%install
%make_install

%find_lang %{name}

# Train on the bundled corpus. The real binary is the libtool one under
# .libs; the wrapper in the build root is not what the profile merge sees.
%pgo
if [ ! -x .libs/autotrace ]; then
	echo "PGO: instrumented autotrace not found" >&2
	find . -type f -name autotrace || true
	exit 1
fi
export LD_LIBRARY_PATH="$PWD/.libs${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
train=$(mktemp -d)
trap 'rm -rf "$train"' EXIT
for img in question-sign text-sans directed-graph; do
	.libs/autotrace -output-format svg -output-file "$train/out.svg" \
		"tests/corpus/images/${img}.png"
	.libs/autotrace -centerline -output-format svg -output-file "$train/center.svg" \
		"tests/corpus/images/${img}.png"
done

%files -f %{name}.lang
%doc AUTHORS COPYING NEWS README.md THANKS
%{_bindir}/autotrace
%{_mandir}/man1/*

%files -n %{libname}
%{_libdir}/*.so.%{major}*

%files -n %{develname}
%{_includedir}/*
%{_libdir}/*.so
%{_libdir}/pkgconfig/*.pc
