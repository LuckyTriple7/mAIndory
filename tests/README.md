# Tests

Prüfen die Seite, ohne ein Bild zu berechnen. ComfyUI wird dabei nachgebaut, es muss also nicht laufen, und eigene Bilder werden nicht angefasst.

```
pip install playwright psutil
python tests/test.py
```

Nötig sind Windows und Microsoft Edge. Einzelne Tests laufen mit ihrem Namen, zum Beispiel `python tests/test.py sperre haltung`.

`python tests/echt.py C:\ComfyUI` prüft Verschlüsselung, Einstellungen und Passwort mit dem echten ComfyUI, ohne Grafikkarte und in einem eigenen Ordner. Das dauert etwa eine Minute.

Der Installer und der Start für Debian lassen sich in WSL prüfen. In den Ordner `venv` der Installation gehört dann vorher ein PyTorch nur für den Prozessor, und `start.py --cpu` startet ohne Grafikkarte.
