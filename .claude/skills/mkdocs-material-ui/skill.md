---
name: mkdocs-material-course-ui
description: Rakentaa ja jäsentää kurssituotannon sivujen ja ulkoasun Material for MkDocs -teemalla selkeäksi, luettavaksi ja visuaalisesti yhtenäiseksi puuttumatta itse opetussisältöön. Käytä aina ulkoasu-, asettelu- tai sivujen tyylitehtävissä sekä uuden materiaalin tuotannossa.
---

# Ulkoasun ja visuaalisen rakenteen säännöt (MkDocs Material)

## 1. Visuaalinen rytmi ja luettavuus
- **Sisältöraja:** Keskity vain ulkoasuun, asetteluun ja MkDocs Material -rakenteisiin. Älä muuta opetussisältöä, pedagogisia ratkaisuja, esimerkkien merkitystä tai tehtävien sisältöä (toinen skill vastaa sisällöstä).
- **Vältä tekstiseiniä:** Pidä leipätekstikappaleet napakoina (noin 3–5 riviä). Käytä otsikkotasoja (`##`, `###`) loogisessa järjestyksessä ilman hyppyjä, jotta kokonaisuus on helppo silmäillä.
- **Listojen välistys:** Jätä aina tyhjä rivi tavallisen tai numeroidun listan eteen ja perään. Lista ei saa olla kiinni otsikossa tai leipätekstissä.
- **Koodilohkot:** Merkitse koodilohkoille (kuten `text`, `mermaid` jne.) selkeä aloitus ja lopetus (esim. ```` ```text ```` tai ```` ```mermaid ```` ja loppuun ```` ``` ````).
- **Rajoita korostusten määrää:** Käytä huomiolaatikoita (`admonition`) harkiten ja vältä useita peräkkäisiä laatikoita ilman välissä olevaa tekstiä.

## 2. Komponenttien roolit
- **Huomiolaatikot (`admonition` / `pymdownx.details`):**
  - Käytä `note` tai `info` määritelmiin ja taustatietoon.
  - Käytä `tip` tai `success` suosituksiin ja hyödyllisiin huomioihin.
  - Käytä `warning` tai `danger` rajoitteisiin, virhetilanteisiin ja sudenkuoppiin.
  - Käytä taitettavia lohkoja (`??? note` / `??? tip`) syventävään lisätietoon ja piilotettaviin ratkaisuihin.
- **Välilehdet (`pymdownx.tabbed`):** Käytä rinnakkaisiin esimerkkeihin, vaiheisiin tai vertailuihin samassa näkymässä.
- **Korttiristikot (`grid cards`):** Käytä kokonaisuuksien, moduulien tai työkalujen selkeään jaotteluun, kun jokaisella kortilla on selkeä otsikko, lyhyt kuvaus ja kohde.
- **Taulukot:** Käytä tietojen, ominaisuuksien tai vertailujen rinnakkaiseen esittämiseen.

## 3. Värit, typografia ja teeman asetukset
- **Hallittu paletti:** Määrittele `mkdocs.yml`-tiedostossa harkittu vaalea ja tumma teemapaletti (`palette`) sekä selkeä typografia (`font`).
- **Teema ja `extra.css` ensin:** Hyödynnä MkDocs Materialin omia komponentteja ja CSS-muuttujia ennen omaa CSS- tai HTML-koodia. Pidä `extra.css` pienenä ja kohdistettuna.
- **Laajennusten varmistus:** Varmista `mkdocs.yml`-tiedostosta, että käytetyt laajennukset (`admonition`, `pymdownx.details`, `pymdownx.tabbed`, `attr_list`, `md_in_html` jne.) ovat käytössä.

## 4. Jatkuva käyttö, rajaukset ja tarkistus
- **Vasen navigaatio (pysyvä rakenne):** Vasemmassa valikossa on koko kurssiluonnoksen moduulirakenne (`mkdocs.yml` -> `nav`) Kurssiluonnokset-osion alla: kurssi on oma alataso, moduuliotsikot näkyvät, mutta niiden oppitunnit ja ala-aiheet avautuvat vasta moduuliotsikkoa klikattaessa. Älä käytä `navigation.expand`-asetusta, joka avaa moduulit oletuksena. Päivitä valikko aina, kun oppitunteja lisätään tai poistetaan: lisää tai poista ne oikean moduulin alle.
- **Oikean laidan sisällysluettelo:** Avoimen sivun TOC näkyy oikealla. Pidä `toc.follow` käytössä teeman ominaisuuksissa. Älä käytä `toc.integrate` tai sivukohtaista `toc: false` -piilotusta ilman erillistä perustetta.
- **Listojen ja koodilohkojen välistys (pysyvä):** Jätä aina tyhjä rivi tavallisen ja numeroidun listan eteen ja perään. Merkitse koodilohkoille kielimerkintä (esim. ```` ```text ````, ```` ```mermaid ````) ja sulje lohko ```` ``` ````-merkinnällä.
- **Sovella uuteen tuotantoon ja kirjaa merkinnät:** Käytä tätä skilliä jatkossa aina uuden materiaalin tuotannossa ja kirjaa tarvittavat merkinnät asianmukaiseen paikkaan (esim. muistioon, lokiin tai työlistaan) repon sääntöjen puitteissa.
- **Älä koske skeemoihin tai vientiin:** Älä muokkaa `skeemat/*.json`-tiedostoja käsin äläkä kirjoita suoraan app-repon sisältöön.
- **Älä muokkaa generoituja sivuja käsin:** Älä muokkaa tiedostoja `docs/kurssit/index.md`, `docs/kurssit/<id>/lahteet.md` ja `docs/kurssien-tila.md` suoraan; käytä projektin generointityökaluja.
- **Säilytä kurssidatan eheys:** Älä keksi lähteitä äläkä muuta oppituntien `status`-tietoja tai front matter -kenttiä ulkoasutyön yhteydessä.
- **Tarkista selaimessa:** Kun muutat ulkoasua tai mallipohjaa, tarkista lopputulos selaimessa (`mkdocs serve`) sekä työpöytä- että mobiilinäkymässä.