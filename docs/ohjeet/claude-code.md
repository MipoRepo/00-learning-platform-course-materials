# Claude Code

Claude Code toimii hubissa **avustajana**, ei hyväksyjänä. Se lukee lähteitä, kirjoittaa luonnoksia ja ajaa työkaluja, mutta ihminen tarkistaa ja hyväksyy.

## Konfiguraatio

| Taso | Tiedosto | Tehtävä |
| :--- | :--- | :--- |
| Projektimuisti | `CLAUDE.md` | Pysyvät ohjeet, rajat ja linkit |
| Asetukset | `.claude/settings.json` | Käyttöoikeudet ja kiellot |
| Komennot | `.claude/commands/*.md` | Käyttäjän käynnistämät työt |
| Agentit | `.claude/agents/*.md` | Erilliset roolit, v1.1 |
| Skills | `.claude/skills/<nimi>/SKILL.md` | Toistuvat työtavat, v1.1 |

`rules/`-hakemistoa ei käytetä. Pysyvät ohjeet ovat `CLAUDE.md`-tiedostossa.

## Komennot

| Komento | Tekee |
| :--- | :--- |
| `/uusi-kurssi <id>` | Luo kurssin rungon ja TODO-pohjan |
| `/tuo-lahteet <id>` | Purkaa lähteet ja täyttää rekisterin |
| `/kirjoita-oppitunti <id> <oppitunti>` | Kirjoittaa Markdown-luonnoksen |
| `/tarkista-kurssi <id>` | Ajaa laadun tarkistukset |
| `/rakenna-json <id>` | Validoi ja muodostaa app-JSONin |
| `/vie-appiin <id>` | Vie hyväksytyn kurssin app-repoon |
| `/tila` | Päivittää dashboardin ja katalogin |

Komennot ovat MVP:n runkoja. Ne toteutetaan vaiheessa 0–2.

## Sallitut ja kielletyt toiminnot

Sallittu:

- tiedostojen luku ja haku repossa
- `mkdocs build` ja `mkdocs serve`
- määritellyt `tyokalut/`-skriptit
- `git status`, `git diff` ja `git log`

Kielletty:

- `.env`-tiedostot, avaimet ja salaisuudet
- force-push ja tuhoavat komennot
- app-repon `content-modules/`-kansion käsin muokkaus
- skeeman muokkaus käsin
- hyväksynnän tekeminen

## Promptien rakenne

| Prompti | Sijainti | Tarkoitus | Versio |
| :--- | :--- | :--- | :--- |
| Järjestelmä | `promptit/00-jarjestelma.md` | Rooli, rajoitteet, skeema ja tyyli | 1.0 |
| Lähteet | `promptit/01-lahteet.md` | Lähteiden tiivistys ja jäsennys | 1.0 |
| Kurssirunko | `promptit/02-kurssirunko.md` | Moduuli- ja oppituntirakenne | 1.0 |
| Oppitunti | `promptit/03-oppitunti.md` | Yhden oppitunnin sisältö | 1.0 |
| Käännös | `promptit/04-kaannos.md` | fi → en | 1.0 |
| Validointi | `promptit/05-validointi.md` | Virheiden etsintä | 1.0 |
| Korjaus | `promptit/06-korjaus.md` | Validointivirheiden korjaus | 1.0 |

Prompti saa syötteenä paikallisen lähdekansion polun. Aineistoa ei liitetä käsin viestiin. Jokaisen promptin rakenne testataan automaattisesti `tyokalut/tests/test_promptit.py`-testillä. Toiminnallinen testi ajetaan yhdellä oikealla lähteellä ja kirjataan `ajot/`-lokkiin.

## AI-ajon loki

Jokaisesta ajosta kirjataan `ajot/`-kansioon:

- päiväys
- malli
- promptin versio tai git-SHA
- lähteet ja snapshot-tiivisteet
- tulos
- tarkistus: `hyvaksytty`, `hylatty` tai `kesken`

Malli, promptiversio ja poimijan versio kiinnitetään toistettavuuden vuoksi.

## Windows

```powershell
$env:PYTHONUTF8 = "1"
py -3 tyokalut/validate_course.py --course fast-english-b1-c2
```

- Käytä `py -3`-komentoa.
- Käytä `pathlib`-kirjastoa.
- Älä luota tiedostojärjestelmän kirjainkoon; CI on case-sensitive.

## Agentit ja skills (v1.1)

Agentit (`kurssisuunnittelija`, `sisaltokirjoittaja`, `lahteet-tarkistaja`, `validoija`) ja skillit (`lahde-purku`, `kurssi-validointi`, `kurssi-vienti`, `todo-hallinta`) otetaan käyttöön vasta, kun työtavat vakiintuvat.
