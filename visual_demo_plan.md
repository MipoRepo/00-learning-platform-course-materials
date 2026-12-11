# Visuaalinen demo suunnitelma: Kurssisisällön hallintajärjestelmä

## Yleiskuva
Tämä suunnitelma kuvaa visuaista demoa kurssisisällön hallintajärjestelmästä, joka on suunniteltu näytettäväksi sovelluksen verkkosivuilla. Kyessä on pelkästään käyttäjälähtöinen suunnitteluesitys — ei toteutusteknologiaa. Mukana on wireframe-kuvaukset ja ominaisuuskuvailut.

## Kohdesivusto
Sovelluksen etusivu / kurssikorttisivut, joissa käyttäjä näkee sisällönrakennusnäkymän.

## Wireframe-kuvaukset

### 1. Sisällönlisäysliittymä (Add Content)
```
+------------------------------------------+
|  [ Kuva ]  [ PDF ]  [ Taulukko ]  [ Linkki ] |
|                                          |
|  Kirjoita otsikko:  [ ___________________ ] |
|                                          |
|  Liitä sisältö:                            |
|  [ Liitä tekstiä ]  [ Selain ]  [ URL-kenttä ] |
|  [ Lataa PDF ]  [ Liiku ja pudota ]       |
|                                          |
|  Kuva/Video-palsta:                        |
|  [ Kuva ]  [ Video ]  [ Esirippu ]         |
|                                          |
|  [ Peru ]  [ Tallenna ]  [ Julkaise ]     |
+------------------------------------------+
```

### 2. Sisällön muokkaus (Edit Content)
```
+------------------------------------------+
|  Otsikko: Fast English – B1 C2, moduuli 3 |
|                                          |
|  [ Muokkaa tekstiä ]  [ Lähdeviitteet ]   |
|                                          |
|  Sisältöalue:                            |
|  > Huomiolokero: "Tärkeä sääntö..."      |
|  > Tekstikappale: "Tässä kuvataan..."     |
|  > Taulukko:                               |
|    | Huomio | Kuvaus                       |
|    |---------|------------------------------|
|    | Sääntö  | Käytä positiivista deklaratiivia |
|    | Esimerkki | "Menemme elokuviin"              |
|                                          |
|  [ Tallenna muutokset ]  [ Peru ]        |
+------------------------------------------+
```

### 3. Videoäänitunnistus (Video Transcription)
```
+------------------------------------------+
|  Videoäänitunnistus & Litterointi         |
|                                          |
|  Lataa video: [ Selain ]  [ Liiku ja pudota] |
|                                          |
|  Tallenne analysoidaan automaattisesti. |
|  Ääni muunnetaan tekstiksi tunnin ajan.  |
|                                          |
|  Tulos:                                    |
|  [ ] Käteinen teksti (transkriptio)       |
|  [ ] Aikakoodatut segmentit             |
|  [ ] Kielioppi- ja sanavihjeet          |
|                                          |
|  [ Lataa txt ]  [ Lataa srt ]  [ Sulje ] |
+------------------------------------------+
```

### 4. Brändiopetusmateriaalipohjat (Brand Templates)
```
+------------------------------------------+
|  Valmistele materiaalisi brändillesi       |
|                                          |
|  [ Perusmalli ]  [ C1-taso ]  [ C2-taso ] |
|  [ Kielioppi ]  [ Arkielämä ]  [ Ääntely] |
|                                          |
|  Esikatselu:                               |
|  +--------------------------------+     |
|  | Etusivun kansi                  |     |
|  | Kurssikuvaus kortteina          |     |
|  | Moduuliluettelo                 |     |
|  +--------------------------------+     |
|                                          |
|  Värit: [ Vaalea sininen ]  [ Tumma ]     |
|  Fontit: [ Otsikko ]  [ Kappale ]       |
|                                          |
|  [ Lataa malli ]  [ Mukauta ]  [ Sulje ] |
+------------------------------------------+
```

### 5. Dashboard-näkymä (Course Content Dashboard)
```
+------------------------------------------+
|  Kurssin sisällön hallintapaneeli          |
|                                          |
|  Moduulit:                                 |
|  [ 0 ] Perusteet                          |
|  [ 1 ] A1–B1 kielioppi                    |
|  [ 2 ] B1 vahvistaminen                   |
|  [ 3 ] B2 rakentaminen                    |
|  [ 4 ] C1 saavuttaminen                   |
|  [ 5 ] C2 jatko                           |
|  [ 6 ] Ääntäminen                         |
|  [ 7 ] CEFR ja resurssit                  |
|                                          |
|  Yhteensä: 8 moduulia, 41 oppituntia      |
|                                          |
|  [ Lisää moduuli ]  [ Järjestä ]  [ Tallenna ] |
+------------------------------------------+
```

## Tuetut tiedostotyypit ja ominaisuudet

### 1. Erimuotoinen teksti
- Tavallinen kappale (paragraph)
- Otsikot (H1, H2, H3)
- Luettelot (numeroitu ja pisteellinen)
- Lainaukset ja huomiolokerot
- Säilytetty lähdeviite `(Lähde: SRC-XXX)`

### 2. PDF-tiedostot
- Lataus ja esikatselu etusivulla
- Sisällön eristäminen ja indeksointi
- Viiteviitteiden lisäys front‑matteriin

### 3. Taulukot (monenlaisessa muodossa)
| Tyyppi | Kuvaus |
|--------|--------|
| Vertailutaulukko | Ominaisuudet, hinnat, vertailu |
| Sääntötaulukko | Kielioppi‑ säännöt ja esimerkit |
| Tehtävätaulukko | Harjoitukset ja mallivastaukset |
| Taulukko­ominaisuudet | Pystysuunta / vaaka, rivejä, värit |

### 4. Suorat verkkosoitteet ja web‑asiakirjat
- URL‑osoitteen liittäminen tekstiin näkyväksi linkiksi
- Suorien verkkosivujen lisääminen sisällön lähteinä
- Verkkopohjaiset asiakirjat (esim. Google Docs, OneDrive) integrointi
- Verkkolinkkien näkyvyyden säätö ja kuvaus

### 5. Videoiden äänentunnistus ja litterointi
- Videoiden lataus ja automaattinen äänen erottaminen
- Speech‑to‑text ‑muunnos (käyttäen hyväksyttyä palvelua, kuin YouTube)
- Aikakoodattu transkriptio, josta voi hakea tiettyjä kohti­kkuulia
- Kielioppi- ja sanasto‑pohjaiset korjausehdotukset
- Mahdollisuus ladata transkriptio teksti- tai subtitle‑muodoissa (txt, srt)

### 6. Kuvien ja videoiden liittäminen
- Paikallisen tiedoston tai verkkolähteen valinta
- Kuvien koon ja sijoituksen säätö (vasemmalta, oikealta, keskitetty)
- Videon toistimen miniminäkymä sisällön seassa
- Vaihtoehtoinen teksti (alt text) brändin säilyttämiseksi

### 7. Esitysten liittäminen ja linkejä
- Sisäiset linkit muihin oppitunteihin, moduuleihin tai resursseihin
- Ulkoiset linkit verkkosivuihin, artikkeleihin tai lähdemateriaaleihin
- Linkkien näkyvyyden säätö (lihavoitu, alaviite, tyylitelty)
- Linkin kuvaus pop‑up ‑ikkunassa

### 8. Oman brändin opetusmateriaalipohjien luonti
- Väriymmärrys brändin ohjeiden mukaisesti
- Fonttipolitiikka (ICT‑termien käyttö englanniksi)
- Logon ja visuaalisen ilmeen integrointi
- Useiden kieliversioiden (fi/en) pohjien samanaikainen luonti
- Tallennettavissa olevat mallit myöhempää käyttöä varten

### 9. Hallintapaneeli kurssirakenteen web‑sisältöön
- Moduulien ja oppituntien kokonaisnäkymä
- Sisällön tilat (luonnos, tarkistettu, hyväksytty)
- Hakutoiminto sisältöihin
- Suodatus kielien ja tason mukaan
- Saatavilla olevien resurssien statistics (lähteet, johdokset)

### 10. Perustason tekstinkäsittely (AI‑professorin luonnosten muokkaus)
- Tekstin korjaus ja parantaminen AI‑tuottaman sisällön perusteella
- Otsikon ehdotukset ja rakenteen ehdotus
- Lähdeviitteiden lisääminen automaattisesti tai ehdotuksena
- Kielioppi- ja sanasto‑tarkistus korjausehdotuksilla
- Tilanteeseen sopivan säilytys tallennettavaksi luonnosteksi tai julkaistavaksi

## Käyttäjän työnkulku

1. **Kirjaudu sisään** hallintapaneeliin
2. **Valitse kurssi** tai luo uusi
3. **Lisää moduuli** – asetta nimi, kuvaus, taso
4. **Lisää oppitunti** – valitse tiedostotyppi (teksti, PDF, taulukko, video)
5. **Lataa tai luo sisältö** – käytä visuaista editoria
6. **Merkitse lähteet** – lisää `(Lähde: SRC-XXX)` ‑viitteet
7. **Käytä esikatselua** – näytä, miltä sisältö näyttää käyttäjälle
8. **Tallenna luonnos** – tallenna jatkettavaksi myöhemmin
9. **Julkaise** – vie sisältö tuotantoon

## Visuaaliset ohjeet suunnittelijoille

### Värit
- Päävärit noudatetaan brändiohjeista (esim. sininen vihreä vaalea sävy)
- Toissijaiset värit: vaalea oranssi (varoitus), vaalean keltainen (kesken), vaalean vihreä (suoritetu)
- Tausta: valkoinen tai erittäin vaalea harmaake

### Tyypit ja lukutavu
- Otsikot: painava, helposti luettava sans‑serif‑fontti
- Kappaleet: tavallinen kappalekoko, riittävä riviväli
- Taulukot: kevyet viivat, selkeät värit eri sarakkeille
- Koodi‑ tai erikoismerkintä: kontrastava väri taustalla

### Whitespace ja välilyönnit
- Tyhjä rivi aina tavallisen ja numeroidun listan eteen ja perään
- Koodikappaleet merkitty kielimerkinnällä (`````text````, ``` ```mermaid``` ``) ja suljettava ``` ``` ‑merkinnällä
- Älä käytä `navigation.expand`‑asetusta, joka avaa moduulit oletuksena

### Erianto
- Vasemmassa valikossa on koko kurssiluonnoksen moduulirakenne (`mkdocs.yml` → `nav`)
- Kurssi on oma alitaso, moduuliotsikot näkyvät, mutta niiden oppitunnit avautuvat vasta moduuliotsikkoa klikattaessa
- Avoinen sivun sisällysluettelo näkyy oikealla: pidä `toc.follow` käytössä

## Yhteys sovelluksen verkkosivuihin

Käytettävä visuaalinen demo liitetään suoraan sovelluksen etusivulle ja kurssikorttisivuille seuraavilla tavoilla:

1. **Sisällön hallintapainike** näkyy käyttäjälle ns. "Muokkaa sisältöä" -toiminnon yhteydessä
2. **Demo‑tila** aktivoidaan erillisestä kuvakkeesta, joka avaa wireframe‑tyyppisen editorin
3. **Esikatselu** ‑näkymä näyttää, miltä sisältö näyttää lopullisilla kursseilla
4. **Brändinäyttö** noudatetaan sovelluksen olemassa olevaa visuaalista ilmettä (värit, fontit, layout)
5. **Helppokäyttöisyys** – demo noudattaa samaa WCAG‑tasoa kuin tuotantoympäristö

Demo ei sisällä oikeaa dataa tai toimintaa – se on staattinen esitys siitä, miltä järjestelmä näyttäisi ja toimisi käyttäjälle.

## Seuraavat vaiheet (demo‑vaihe)

1. Piirrä käsityökaluilla tai diagrammeilla yllä olevat wireframe‑kuvaukset
2. Tee PDF‑tiedosto (ns. "visual_demo_plan.pdf") projekti­juureen `f:\00-Learning-platform-course-materials\`‑kansioon
3. Liitä PDF mukaan näkyvään materiaaliin tässä konversation aikana
4. Vahvista, että kuvaukset vastaavat MkDocs‑materialien ja kurssin visuaalista ilmettä
5. Esitä suunnitelma käyttäjälle ja kerää palautetta jatkoa varten

## Tiedostotoimet

Luo PDF‑tiedosto projekti­juureen seuraavasti:
- Polku: `f:\00-Learning-platform-course-materials\visual_demo_plan.pdf`
- Sisältö: Yllä olevat kuvaukset ja wireframe‑kuvaukset yhdessä dokumentissa
- Formaatti: PDF, jossa on selkeät otsikot, luettelot ja esimerkit

**Huomio:** Tämä on visuaalinen suunnitelma vain — varsinaista sovelluslogiikkaa, tietokannan rakennetta tai toteutus‑koodia ei tässä vaiheessa luoda. Tarkoituksena on esittää käyttäjälähtöinen suunnitelma ja saada siihen palautetta ennen teknistä toteutusta.
