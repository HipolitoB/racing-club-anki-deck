# racing-club-anki-deck

## About

`racing-club-anki-deck` is a zero-dependency Python generator that builds an 18-card Anki `.apkg` flashcard deck covering Racing Club de Avellaneda's official championships.

## Features

- **Self-Contained `.apkg` Compilation:** Generates valid Anki SQLite databases and zip archives using Python's standard library.
- **Verified Output:** Backed by offline unit tests (`tests/test_deck.py`) and GitHub Actions CI.

## How to Use

### Build & Test

```bash
python -m unittest discover -s tests -v
```
