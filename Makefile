ID      = io.github.elkhaligy.Paroles
VERSION = $(shell sed -n 's/^__version__ = "\(.*\)"/\1/p' paroles/__init__.py)
PREFIX ?= /usr/local
BIN     = $(PREFIX)/bin
SHARE   = $(PREFIX)/share
CODE    = $(shell find paroles -name "*.py" -o -name "*.css")
FOLDERS = $(shell find paroles -depth -type d -not -name __pycache__)
FILL    = sed -e 's|@bindir@|$(BIN)|' -e 's|@pkgdatadir@|$(SHARE)/paroles|'

.PHONY: run test install uninstall deb version

run:
	python3 -m paroles

test:
	python3 -m unittest

install:
	for f in $(CODE); do install -Dm644 $$f "$(DESTDIR)$(SHARE)/paroles/$$f" || exit 1; done
	install -d "$(DESTDIR)$(BIN)" "$(DESTDIR)$(SHARE)/applications"
	$(FILL) data/paroles.in > "$(DESTDIR)$(BIN)/paroles"
	chmod 755 "$(DESTDIR)$(BIN)/paroles"
	$(FILL) data/$(ID).desktop.in > "$(DESTDIR)$(SHARE)/applications/$(ID).desktop"
	chmod 644 "$(DESTDIR)$(SHARE)/applications/$(ID).desktop"
	install -Dm644 data/$(ID).svg "$(DESTDIR)$(SHARE)/icons/hicolor/scalable/apps/$(ID).svg"
	install -Dm644 data/$(ID).metainfo.xml "$(DESTDIR)$(SHARE)/metainfo/$(ID).metainfo.xml"

# Removes only the files that install created, then any folders left empty.
uninstall:
	for f in $(CODE); do rm -f "$(DESTDIR)$(SHARE)/paroles/$$f"; done
	for d in $(FOLDERS); do \
		rmdir "$(DESTDIR)$(SHARE)/paroles/$$d" 2>/dev/null || true; done
	rmdir "$(DESTDIR)$(SHARE)/paroles" 2>/dev/null || true
	rm -f "$(DESTDIR)$(BIN)/paroles"
	rm -f "$(DESTDIR)$(SHARE)/applications/$(ID).desktop"
	rm -f "$(DESTDIR)$(SHARE)/icons/hicolor/scalable/apps/$(ID).svg"
	rm -f "$(DESTDIR)$(SHARE)/metainfo/$(ID).metainfo.xml"

deb:
	packaging/build-deb.sh $(VERSION)

version:
	@echo $(VERSION)
