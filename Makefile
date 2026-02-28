.PHONY: game tui

STEWARD := /Users/zhenchen/nexus/.venv/bin/steward

game:
	uv run snake-game

tui:
	$(STEWARD) --tui $(ARGS)
