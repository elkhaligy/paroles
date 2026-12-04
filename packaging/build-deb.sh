#!/bin/sh
# Build dist/paroles_VERSION_all.deb. Run through `make deb`.
set -eu
version=$1
stage=$(mktemp -d)  # fresh each time, so old files never end up in the package
chmod 755 "$stage"

make install DESTDIR="$stage" PREFIX=/usr
install -Dm644 LICENSE "$stage/usr/share/doc/paroles/copyright"
install -d "$stage/DEBIAN" dist
sed "s/@version@/$version/" packaging/control.in > "$stage/DEBIAN/control"
dpkg-deb --root-owner-group --build "$stage" "dist/paroles_${version}_all.deb"
