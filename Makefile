LATEX ?= tectonic

.PHONY: article dist clean
article:
	mkdir -p build
	$(LATEX) -o build article.tex

dist:
	mkdir -p dist
	zip -q dist/expiry-date-recognition.zip article.tex misisarticle.cls LICENSE figures/*.jpg figures/*.png

clean:
	rm -rf build dist
