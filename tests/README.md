# Tests

Prüfen die Seite, ohne ein Bild zu berechnen. ComfyUI wird dabei nachgebaut, es muss also nicht laufen, und eigene Bilder werden nicht angefasst.

```
pip install playwright
python tests/test.py
```

Nötig sind Windows und Microsoft Edge. Einzelne Tests laufen mit ihrem Namen, zum Beispiel `python tests/test.py sperre haltung`.

`python tests/echt.py C:\ComfyUI` prüft Verschlüsselung, Einstellungen und Passwort mit dem echten ComfyUI, ohne Grafikkarte und in einem eigenen Ordner. Das dauert etwa eine Minute.
