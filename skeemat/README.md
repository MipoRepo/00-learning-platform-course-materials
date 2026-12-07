# Skeemat

Tämä kansio sisältää **generoidut** JSON Schemat. Skeeman ainoa totuuden lähde on app-repon `backend/schemas.py` (`CourseManifest`, `ModuleInfo`, `LessonReference`, `LessonDetail`, `ContentBlock`).

## Säännöt

- Älä muokkaa `skeemat/*.json`-tiedostoja käsin.
- Aja `sync_schema.py`, kun app-repon skeema muuttuu.
- `skeemat/VERSION` sisältää skeemaversion.
- CI vertaa generoitua skeemaa commitoituun; ero kaataa buildin.

## Tiedostot

| Tiedosto | Sisältö | Lähde |
| :--- | :--- | :--- |
| `course.schema.json` | Kurssin manifesti (`course.json`) | `CourseManifest` |
| `module.schema.json` | Moduulin metadata | `ModuleInfo` |
| `lesson-reference.schema.json` | Oppituntiviittaus | `LessonReference` |
| `lesson-detail.schema.json` | Oppitunnin sisältö | `LessonDetail` |
| `content-block.schema.json` | Sisältölohko | `ContentBlock` |

Tiedostot generoi `sync_schema.py` app-repon `backend/schemas.py`-tiedostosta. `validate_course.py` validoi `course.schema.json`- ja `lesson-detail.schema.json`-tiedostoja vasten automaattisesti, kun ne ovat olemassa.

```powershell
$env:PYTHONUTF8 = "1"
py -3 tyokalut/sync_schema.py --app-root ..\00-Learning-platform-app
py -3 tyokalut/sync_schema.py --check
```

`requirements.txt` pinnaa Pydanticin samaan versioon kuin app-repo, jotta generoitu JSON on identtinen hubissa ja CI:ssä.

## Versionti

1. App-repon skeema muuttuu.
2. `sync_schema.py` generoi uudet JSON Schemat.
3. `skeemat/VERSION` päivitetään.
4. `validate_course.py` validoi sisällön uutta skeemaa vasten.
5. Vanha sisältö migratoidaan tai hylätään.

## Yhteensopivuus

- Hubi ja app käyttävät samaa skeemaversiota.
- Jos versiot eroavat, vienti estetään.
- `export_course.py` kirjaa `schema_version`-kentän vientiraporttiin.
