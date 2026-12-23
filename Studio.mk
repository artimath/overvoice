SHELL := /bin/bash
.DEFAULT_GOAL := studio
STUDIO=.build/Overvoice Studio.app
BIN=$(STUDIO)/Contents/MacOS/Overvoice Studio
RES=$(STUDIO)/Contents/Resources
.PHONY: studio check-studio studio-zip

.build/Bank/.verified: Studio/Bank.tsv
	mkdir -p .build/Bank
	set -eu; while read -r file sum url; do \
	  path=".build/Bank/$$file"; \
	  if ! test -e "$$path"; then curl --fail --silent --show-error --location --retry 2 --remove-on-error -o "$$path" "$$url"; fi; \
	  printf '%s  %s\n' "$$sum" "$$path" | shasum -a 256 -c -; \
	done < Studio/Bank.tsv
	touch "$@"

studio: .build/Bank/.verified
	blood --frozen pkg fetch
	mkdir -p "$(STUDIO)/Contents/MacOS" "$(RES)/Bank"
	blood --db .build/session-db build studio.main -o "$(BIN)"
	cp Studio/Info.plist "$(STUDIO)/Contents/"
	cp LICENSE BLOOD-LICENSE Studio/Bank.tsv "$(RES)/"
	while read -r file sum url; do cp ".build/Bank/$$file" "$(RES)/Bank/$$file"; done < Studio/Bank.tsv
	codesign --force --sign - "$(STUDIO)"
	codesign --verify --strict "$(STUDIO)"

check-studio: studio
	blood --db .build/session-db check
	blood --db .build/session-db test
	python3 tests/studio.py "$(BIN)"

studio-zip: check-studio
	ditto -c -k --keepParent --norsrc "$(STUDIO)" .build/Overvoice-Studio-macOS-arm64.zip
