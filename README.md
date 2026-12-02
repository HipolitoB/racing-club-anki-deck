# Racing Club Championships Anki Deck Generator

Zero-dependency Python 3.12 stdlib generator compiling **Racing Club de Avellaneda** official football championships (Primera División titles, Copas Nacionales, Copa Libertadores 1967, Intercontinental 1967, Supercopa 1988, Copa Sudamericana 2024, and Recopa Sudamericana 2025) into a clean `.apkg` Anki deck.

## Build Deck & Run Tests
```powershell
python build_racing_deck.py --output Racing_Club_Championships.apkg
python -m unittest discover -s tests -v
```
