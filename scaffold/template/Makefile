# cookbook §7 · the one command every repo answers to. See ./verify.sh.
.DEFAULT_GOAL := help

.PHONY: help verify

help:  ## this list
	@grep -hE "^[a-z-]+:.*##" $(MAKEFILE_LIST) | sed "s/:.*## /\t/" | expand -t20

verify:  ## every check this repo can run, one line each, one verdict
	@./verify.sh
