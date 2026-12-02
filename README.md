# Python Raytracer

Prosty ray tracer napisany w Pythonie, oferujący dwa sposoby prezentowania wyniku:

- **Pygame** – interaktywne okno z podglądem, sterowaniem kamerą i renderowaniem progresywnym.
- **PNG** – renderowanie bez okna oraz zapis kolejnych etapów i końcowego obrazu do plików PNG.

## Przykładowe rendery

Poniżej przedstawiono przykładowe obrazy wygenerowane przez ray tracer. Pliki źródłowe znajdują się w katalogu **imgs/**.

### Scena domyślna

![Przykładowy render sceny domyślnej](imgs/output.png)

### Oświetlenie powierzchniowe i ambient

![Przykładowy render z oświetleniem powierzchniowym i ambient](imgs/output_area&ambient_light.png)

### Oświetlenie bezpośrednie i punktowe

![Przykładowy render z oświetleniem bezpośrednim i punktowym](imgs/output_direct&point_light.png)

## Instalacja

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Windows (PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Po aktywowaniu środowiska **venv** jego nazwa powinna pojawić się w wierszu poleceń. Przy kolejnych uruchomieniach programu wymagane jest ponowne aktywowanie środowiska. Dezaktywacja środowiska:

```bash
deactivate
```

## Uruchomienie

### Tryb interaktywny (Pygame)

Domyślnym trybem uruchomienia jest Pygame:

```bash
python main.py
```

Dostępne jest również jawne określenie trybu, pliku sceny, liczby wątków oraz ścieżki zapisu:

```bash
python main.py --viewer pygame --scene scene.json --threads 8 --output output.png
```

Okno aplikacji zawiera obszar obrazu o rozmiarze 400 × 400 pikseli oraz dolny panel sterowania.

### Tryb zapisu do PNG

Renderowanie bez otwierania okna interaktywnego:

```bash
python main.py --viewer png
```

Przykład z określeniem pliku sceny i ścieżki pliku wynikowego:

```bash
python main.py --viewer png --scene scene_area_light.json --threads 8 --output output.png
```

Tryb PNG zapisuje kolejne próbki renderowania w katalogu **out/** (np. **out/output_1.png**, **out/output_2.png** itd.). Po zakończeniu renderowania końcowy obraz zapisywany jest pod wskazaną ścieżką, domyślnie **output.png**.

### Dostępne argumenty

| Argument | Domyślna wartość | Opis |
| --- | --- | --- |
| -s, --scene | scene.json | Plik sceny w formacie JSON. |
| --viewer | pygame | Sposób prezentacji: pygame albo png. |
| -t, --threads | 8 | Liczba wątków renderujących (wartość musi wynosić co najmniej 1). |
| -o, --output | output.png | Ścieżka końcowego pliku PNG; w trybie Pygame również ścieżka zapisu aktualnego widoku. |

## Sterowanie w trybie Pygame

Sterowanie kamerą odbywa się za pomocą klawiatury i myszy. Obsługa klawiatury wymaga, aby okno aplikacji było aktywne (posiadało fokus).

| Sterowanie | Działanie |
| --- | --- |
| **W / S** | Ruch kamery do przodu / do tyłu. |
| **A / D** | Ruch kamery w lewo / w prawo. |
| **Spacja** | Ruch kamery w górę. |
| **Ctrl** (lewy lub prawy) | Ruch kamery w dół. |
| Przytrzymanie lewego przycisku myszy nad obrazem i ruch myszy | Obrót kamery. Na czas obracania kursor jest ukrywany, a sterowanie myszą przechwytywane przez okno. Zwolnienie przycisku kończy obracanie. |
| Kliknięcie pola **Render** w dolnym panelu | Przełączenie między podglądem na żywo a pełnym renderowaniem. |
| **P** lub **F12** | Zapis aktualnie wyświetlanej klatki do pliku PNG. |
| Przycisk **Save PNG** w dolnym panelu | Zapis aktualnie wyświetlanej klatki do pliku PNG. |
| **Esc** lub zamknięcie okna | Zakończenie działania programu. |

### Podgląd i renderowanie

Po uruchomieniu pole **Render** pozostaje wyłączone. W tym trybie wyświetlany jest podgląd na żywo, aktualizowany podczas zmiany położenia lub kierunku kamery. Włączenie pola **Render** uruchamia pełne renderowanie. Postęp renderowania prezentowany jest w dolnym panelu. Zmiana położenia lub kierunku kamery powoduje rozpoczęcie przygotowywania obrazu dla nowego widoku.

Zapis PNG obejmuje **aktualnie wyświetlaną klatkę**. W trybie podglądu może ona przedstawiać nieukończony obraz. W celu zapisania pełnego renderu wymagane jest oczekiwanie na komunikat o zakończeniu renderowania, a następnie użycie klawisza **P**, **F12** lub przycisku **Save PNG**.

## Testy

Testy jednostkowe uruchamiane są z głównego katalogu projektu:

```bash
python -m unittest discover -s tests -v
```
