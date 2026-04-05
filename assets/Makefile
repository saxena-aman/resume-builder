.PHONY: build clean

IMAGE_NAME := resume-builder-latex

build:
	$(eval RESUME_FILE := $(firstword $(wildcard *_Resume.tex)))
	@if [ -z "$(RESUME_FILE)" ]; then \
		echo "ERROR: No *_Resume.tex file found in current directory."; \
		echo "Make sure you are running 'make build' from inside the company folder."; \
		exit 1; \
	fi
	@echo "Building Docker image (xelatex + TeX Live)..."
	docker build -t $(IMAGE_NAME) .
	@echo "Compiling $(RESUME_FILE)..."
	docker run --rm -v $$(pwd):/data $(IMAGE_NAME) -interaction=nonstopmode $(RESUME_FILE)
	@echo "Compiling Cover_Letter.tex..."
	docker run --rm -v $$(pwd):/data $(IMAGE_NAME) -interaction=nonstopmode Cover_Letter.tex
	@echo ""
	@echo "Done. PDFs generated:"
	@ls -lh *.pdf 2>/dev/null || echo "  (no PDFs found — check .log file for errors)"

clean:
	rm -f *.aux *.log *.out
