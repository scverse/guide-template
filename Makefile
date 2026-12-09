# Run from the guide root. CI runs guide-template's own copy with `make -f .guide-template/Makefile`.
T := $(dir $(lastword $(MAKEFILE_LIST)))
BOOK := jupyter-book

.PHONY: serve build dropdown clean pdf preview-brand

serve:
	cd $(BOOK) && jupyter book start

build:
	cd $(BOOK) && jupyter book build --html

dropdown:
	python3 $(T)scripts/dropdowns/insert_dropdowns.py

clean:
	cd $(BOOK) && jupyter book clean --all

pdf:
	python3 $(T)scripts/prebuild/pdf_toc.py
	cd $(BOOK) && jupyter book build --pdf

preview-brand:
	$(T)scripts/dev/preview_brand.sh
