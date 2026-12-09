---
id: 03-01-edistynyt-kielioppi-ja-sanasto
title: Edistynyt kielioppi ja sanasto – tarkkuutta B2-tasolle
module: 03-b2-rakentaminen
language: fi
status: hyväksytty
sources: [SRC-0001#moduuli-13, SRC-0001#moduuli-14]
---

## Tavoite

Tämän oppitunnin jälkeen osaat käyttää perfect- ja continuous-muotoja sekä passiivia merkityksen tarkentamiseen. Osaat välittää toisen henkilön puheen reported speech -rakenteella ja ilmaista menneitä tilanteita modaaliverbeillä. Lisäksi osaat käyttää kollokaatioita, phrasal verbejä ja rekisteriä niin, että kielesi kuulostaa luonnollisemmalta. (SRC-0001#moduuli-13)

B2-tasolla kielioppi ei enää riitä, että lause on oikein. Sen pitää kertoa täsmälleen oikea sävy ja aikajärjestys. Tässä oppitunnissa rakennamme kerroksia B1:n perustan päälle.

## Perfect- ja continuous-muodot

Present perfect kertoo, että mennyt tapahtuma liittyy nykyhetkeen. Past perfect kertoo, että tapahtuma oli valmis ennen toista mennyttä tapahtumaa. Future perfect kertoo, että tapahtuma on valmis tiettyyn tulevaan hetkeen mennessä.

| Muoto | Käyttö | Esimerkki | Aikajärjestys |
| :--- | :--- | :--- | :--- |
| Present perfect | Tulos näkyy nyt | We have completed the migration. | Menneisyys → nyt |
| Past perfect | Ennen toista mennyttä | The build had failed before we deployed. | Menneisyys 1 → menneisyys 2 |
| Future perfect | Valmis tulevaan hetkeen | By Friday, we will have finished testing. | Nyt → tulevaisuus |
| Present perfect continuous | Kestänyt, näkyvä seuraus | I have been reviewing logs all morning. | Alku → nyt |
| Past perfect continuous | Kestänyt ennen mennyttä | She had been working on it for weeks. | Alku → menneisyys |

Aikajärjestys on tärkeä erityisesti raportoinnissa. Jos kerrot, että bugi oli korjattu ennen julkaisua, käytä past perfectiä: `We had fixed the bug before the release`. Jos käytät past simplea, kuulija voi ymmärtää, että korjaus tapahtui julkaisun jälkeen.

## Passiivi ja tekijän häivyttäminen

Passiivi korostaa tekemistä, ei tekijää. Sitä käytetään, kun tekijä on tuntematon, itsestään selvä tai vähemmän tärkeä kuin tulos. Teknisessä kirjoittamisessa passiivi on yleinen, koska prosessi on usein tärkeämpi kuin yksittäinen henkilö.

| Aktiivi | Passiivi | Milloin passiivi sopii |
| :--- | :--- | :--- |
| The team deployed the service. | The service was deployed. | Raportissa tulos ratkaisee |
| Someone found a vulnerability. | A vulnerability was found. | Tekijä ei ole tiedossa |
| We are testing the new build. | The new build is being tested. | Prosessi on käynnissä |
| They will review the design. | The design will be reviewed. | Vastuuhenkilö ei ole olennainen |
| The developer had fixed the bug. | The bug had been fixed. | Aikajärjestys tärkeä |

Passiivia ei pidä käyttää joka lauseessa. Jos vastuu on tärkeä, kerro tekijä. `The release was delayed` ei kerro, kuka päätti viivästyksestä. `The product team delayed the release` kertoo.

## Reported speech ja menneet modaalit

Reported speech siirtää puheen toiseen hetkeen. Yleensä aikamuoto siirtyy taaksepäin: present → past, past → past perfect, will → would. Pronominit ja aikamääreet muuttuvat tilanteen mukaan.

| Suora lainaus | Reported speech | Huomio |
| :--- | :--- | :--- |
| “I will review it today.” | She said she would review it that day. | will → would, today → that day |
| “We are testing now.” | They said they were testing then. | present continuous → past continuous |
| “I have finished.” | He said he had finished. | present perfect → past perfect |
| “Can you help?” | She asked if I could help. | Kysymys → if-lause |
| “Don’t deploy on Friday.” | He told us not to deploy on Friday. | Kieltolause → not to |

Menneen ajan modaalit ilmaisevat arviota tai jälkiviisautta. `Should have` tarkoittaa, että jotain olisi pitänyt tehdä. `Might have` tarkoittaa, että jotain on saattanut tapahtua. `Could have` tarkoittaa, että jotain olisi ollut mahdollista tehdä.

| Ilmaus | Merkitys | Esimerkki |
| :--- | :--- | :--- |
| should have + partisiipi | olisi pitänyt | We should have tested the migration. |
| might have + partisiipi | on saattanut | The token might have expired. |
| could have + partisiipi | olisi voinut | We could have caught it earlier. |
| must have + partisiipi | on täytynyt | The config must have changed. |
| needn’t have + partisiipi | ei olisi tarvinnut | You needn’t have rewritten the whole file. |

!!! warning "Yleinen virhe"
    Älä käytä `should have` -rakenteessa menneen ajan muotoa. Oikein on `should have gone`, ei `should have went`. Sama koskee kaikkia perfect-rakenteita: pääverbi on partisiipissa, ei imperfektissä.

## Kollokaatiot ja phrasal verbs

Kollokaatio on sanojen vakiintunut yhdistelmä. `Make a decision` on oikein, `do a decision` on väärin. `Meet a deadline` on oikein, `reach a deadline` kuulostaa oudolta. Kun opit sanan, opi samalla sen tyypillinen kumppani.

| Yleinen ilmaus | Merkitys | Väärä tai epäluonteva |
| :--- | :--- | :--- |
| meet a deadline | saavuttaa määräaika | do a deadline |
| raise a concern | tuoda huoli esiin | put a concern up |
| carry out a review | toteuttaa katselmus | make a review |
| roll out a feature | ottaa ominaisuus käyttöön | roll a feature out (harvoin) |
| take ownership | ottaa vastuu | make ownership |
| reach an agreement | päästä sopimukseen | arrive to an agreement |
| run a test | suorittaa testi | do a test (arkikielessä mahdollinen) |
| address an issue | käsitellä ongelmaa | solve an issue (eri merkitys) |

Phrasal verb koostuu verbistä ja partikkelista, ja merkitys voi olla täysin erilainen kuin osiensa summa. `Carry out` tarkoittaa toteuttaa, `carry on` jatkaa ja `carry over` siirtää seuraavaan jaksoon. Opettele ne lauseissa.

| Phrasal verb | Merkitys | Esimerkki |
| :--- | :--- | :--- |
| carry out | toteuttaa | We carried out a security review. |
| roll out | ottaa käyttöön | We rolled out the feature to all users. |
| follow up | seurata | I’ll follow up with the vendor. |
| bring up | ottaa puheeksi | She brought up a valid concern. |
| sort out | selvittää | We need to sort out the permissions. |
| back up | varmuuskopioida | Back up the database before the migration. |

ICT-kollokaatiot liittyvät teknisiin työkaluihin. Ne ovat vakiintuneita yhdistelmiä, joita käytetään tyypillisesti toimintaan liittyvissä tilanteissa.

| ICT-kollokaatio | Merkitys | Esimerkki |
| :--- | :--- | :--- |
| provision infrastructure | varmistaa infrastruktuurin | We provisioned the new production environment. |
| debug a production issue | korjata tuotteen ongelman | We debugged a production issue this week. |
| refactor legacy code | uudelleenrakentaa vanha koodi | The team refactored legacy code. |
| review a pull request | katsella pull requestin | I review a pull request every Friday. |

## Rekisteri

Rekisteri tarkoittaa kielen muodollisuuden tasoa. Sama asia voidaan sanoa arkitilanteessa, asiakasviestissä tai johtoryhmälle. B2-tasolla sinun pitää tunnistaa ero ja valita tilanteeseen sopiva muoto.

| Arkikielinen | Ammatillinen | Muodollinen |
| :--- | :--- | :--- |
| We’ll fix it soon. | We’ll address the issue this week. | The issue will be resolved during the current sprint. |
| Can you send it? | Could you share the document? | We would appreciate receiving the document by Friday. |
| It’s a big problem. | It’s a significant risk. | The issue represents a material risk to the timeline. |
| I think it’s wrong. | I’m not sure that’s accurate. | I would question the accuracy of that statement. |

## Harjoitus

Kirjoita 200–250 sanan tapahtumaketju työtilanteesta, jossa jokin meni pieleen ja korjattiin. Käytä vähintään kahta past perfect -rakennetta, yhtä passiivia ja yhtä menneen ajan modaalia. Erottele tekstissä tausta, tapahtuma ja seuraus.

Muunna sen jälkeen viisi kollegan kommenttia reported speech -muotoon. Käytä sekä `said that` että `asked if` -rakenteita. Tarkista, että aikamuodot ja pronominit siirtyvät oikein.

Kirjoita lopuksi kahdeksan omaa lausetta, joissa käytät kahdeksaa eri kollokaatiota tai phrasal verbiä. Käytä jokaista sanaa työkontekstissa, ei irrallisena.

## Työelämän sovellus

Kirjoita 180 sanan kuvaus siitä, miten ominaisuus viedään tuotantoon. Käytä passiivia prosessin kuvaamiseen ja aktiivia vastuiden nimeämiseen. Kerro, mitä testataan, kuka hyväksyy julkaisun ja miten käyttöönottoa seurataan.

Pidä sen jälkeen lyhden suullisen selitys samasta prosessista (noin 180 sanaa). Käytä ilmauksia `is tested`, `is reviewed`, `is rolled out` ja `is monitored`. Vastaa lopuksi kysymykseen, mitä olisi pitänyt tehdä toisin. Tämä harjoitus valmentaa B2-näytön teknistä selitystä. (SRC-0001#moduuli-14)

## Arviointikriteerit

| Kohde | Kriteeri | Sidottu oppitunnin tavoitteisiin |
| :--- | :--- | :--- |
| Rakenne | Välitä tärkeät aikajuon merkit | Past perfect ja passiivi rakennetta tarvitaan |
| Sanasto | Käytä oikeita kollokaatioita | ICT-kollokaatiot käytössä |
| Viestintä | Erot telemaattinen ja kirjallinen viesti | Välillinen selkeys |

## Yhteenveto

Perfect-muodot kertovat aikajärjestyksestä, passiivi korostaa tulosta ja reported speech siirtää puheen toiseen hetkeen. Menneet modaalit ilmaisevat arviota jälkikäteen. Kollokaatiot ja phrasal verbit tekevät kielestä luonnollista, ja rekisteri kertoo, ymmärrätkö tilanteen vaatimukset.

Seuraavassa oppitunnissa siirrymme yhteiskunnallisiin aiheisiin, eri aksentteihin ja lähteiden arviointiin.
