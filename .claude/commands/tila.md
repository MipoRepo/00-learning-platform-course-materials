---
description: Päivittää dashboardin, katalogin ja julkiset lähdeluettelot
allowed-tools: Read, Glob, Grep, Bash(py -3 tyokalut/koosta_todo.py:*), Bash(py -3 tyokalut/koosta_sivut.py:*)
---

# /tila

Päivitä projektin tila, dashboard, katalogi ja julkiset lähdeluettelot.

## Vaiheet

1. Aja `py -3 tyokalut/koosta_todo.py`.
2. Aja `py -3 tyokalut/koosta_sivut.py`.
3. Tarkista, että generoidut sivut vastaavat commitoituja tiedostoja.
4. Aja `mkdocs build --strict`.
5. Raportoi lyhyesti: valmiit tehtävät, seuraava tehtävä ja estot.

## Rajat

- Älä muokkaa generoituja sivuja käsin.
- Älä merkitse tehtävää valmiiksi ilman hyväksymiskriteerin täyttymistä.
- Jos generaattori puuttuu (HUB-035 tai HUB-045), tee vain yhteenveto olemassa olevista tiedostoista.
