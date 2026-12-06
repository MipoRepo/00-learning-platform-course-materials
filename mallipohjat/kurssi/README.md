# Kurssin mallipohja

Tämä kansio sisältää kurssin rungon mallipohjan. `scaffold_course.py` käyttää sitä uuden kurssin luomiseen.

## Luotavat polut

```text
docs/kurssit/<id>/
├── index.md
├── todo.md
├── suunnitelma.md
├── lahteet.md
├── hyvaksynta.md
├── paatokset.md
└── luonnos/
    ├── index.md
    └── en/

tuotanto/kurssit/<id>/
├── tuotanto.json
├── lahteet/
│   ├── lahderekisteri.json
│   ├── alkuperaiset/
│   ├── kasitellyt/
│   └── snapshots/
├── ajot/
├── sisalto/
│   ├── fi/
│   └── en/
├── validointi/
└── vienti/
```

## Pakolliset tiedot

| Kenttä | Tiedosto | Esimerkki |
| :--- | :--- | :--- |
| `course_id` | `tuotanto.json` | `fast-english-b1-c2` |
| `title` | `tuotanto.json` | `Fast English (B1 → C2) – Tehokurssi` |
| `status` | `tuotanto.json` | `luonnos` |
| `languages` | `tuotanto.json` | `["fi", "en"]` |
| `owner` | `tuotanto.json` | `Mikko Pohjola` |
| `source_registry` | `tuotanto.json` | `lahteet/lahderekisteri.json` |

## Säännöt

- Kurssitunnus on pieni, nollapadattu ja sama kuin app-repossa.
- Älä luo kahta rinnakkaista sisältöä. Markdown on lähde, JSON generoidaan.
- Älä commitoi alkuperäisiä lähteitä.
- Älä kirjoita `sisalto/`-kansiota käsin.

## Luo kurssi

```powershell
$env:PYTHONUTF8 = "1"
py -3 tyokalut/scaffold_course.py --id <kurssi-id> --title "<Kurssin nimi>"
```

Työkalu on idempotentti: se ei ylikirjoita olemassa olevia tiedostoja ilman erillistä lippua.
