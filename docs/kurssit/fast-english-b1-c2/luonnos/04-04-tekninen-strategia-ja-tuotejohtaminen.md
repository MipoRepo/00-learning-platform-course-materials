---
id: 04-04-tekninen-strategia-ja-tuotejohtaminen
title: Tekninen strategia, arkkitehtuuri ja tuotejohtaminen
module: 04-c1-saavuttaminen
language: fi
status: luonnos
sources: [SRC-0001#moduuli-37, SRC-0001#moduuli-38]
estimated_minutes: 55
---

## Tavoite

Tämän oppitunnin jälkeen osaat perustella arkkitehtuuriperiaatteita, teknistä velkaa, tietoturvaa ja pitkän aikavälin valintoja. Osaat verrata vaihtoehtoja kriteerien, riskien ja oletusten avulla. Osaat myös yhdistää roadmapin, mittarit, priorisoinnin ja liiketoimintatavoitteet sekä perustella tuotepäätöksen, jossa nopea kasvu ja ylläpidettävyys ovat ristiriidassa. (SRC-0001#moduuli-37)

Tekninen strategia ei ole lista teknologioita. Se on sarja perusteltuja valintoja siitä, mitä tehdään, mitä ei tehdä ja miksi. Hyvä strategia kestää kysymyksen `mitä tapahtuu, jos olemme väärässä`.

## Arkkitehtuuriperiaatteet

Arkkitehtuuriperiaate on sääntö, joka ohjaa päätöksiä tilanteissa, joissa vaihtoehtoja on useita. `Prefer managed services` on periaate. Se ei kerro, mitä palvelua käytetään, mutta se rajaa valintoja ja tekee päätöksistä johdonmukaisia.

| Periaate | Mitä tarkoittaa | Kompromissi |
| :--- | :--- | :--- |
| Prefer managed services | Vähemmän operatiivista työtä | Suurempi toimittajariippuvuus |
| Design for failure | Oleta, että osa järjestelmästä pettää | Monimutkaisempi toteutus |
| Keep boundaries clear | Palveluilla selkeät vastuut | Vaatii kurinalaista suunnittelua |
| Automate the critical path | Testaus ja julkaisu automatisoitu | Alkuinvestointi |
| Make decisions reversible | Pienet, peruttavat askeleet | Hitaampi eteneminen joissain tapauksissa |

Tekninen velka on metafora, ei syytös. Se tarkoittaa valintaa, joka nopeuttaa nyt mutta kasvattaa kustannusta myöhemmin. Velkaa voi olla tietoista tai tahatonta. Tärkeintä on, että se on näkyvää ja että sen takaisinmaksusta päätetään.

| Velan tyyppi | Esimerkki | Miten käsitellään |
| :--- | :--- | :--- |
| Tietoinen aikapaine | Kova koodattu konfiguraatio ennen julkaisua | Kirjaa ja korjaa seuraavassa sprintissä |
| Puuttuva testaus | Manuaalinen regressiotestaus | Automatisoi kriittiset polut |
| Vanhentunut riippuvuus | Vanha kirjasto ilman tukea | Päivitä vaiheittain |
| Epäselvä omistajuus | Kukaan ei vastaa moduulista | Nimeä omistaja |
| Dokumentaation puute | Uusi tiimi ei ymmärrä järjestelmää | Kirjoita päätösmuistio |

Tietoturva on arkkitehtuurin ominaisuus, ei lisäosa. Uhkamalli kysyy, mikä voi mennä pieleen, kuka hyötyy ja mitä estetään. `We have authentication` ei riitä. Pitää tietää, mitä uhkaa vastaan suojaudutaan ja mitä jää jäljelle.

| Kysymys | Esimerkki | Vaikutus |
| :--- | :--- | :--- |
| Mikä on suojattava asia? | Asiakastiedot ja maksutapahtumat | Määrittää kontrollit |
| Kuka on uhka? | Ulkopuolinen hyökkääjä, sisäinen virhe | Määrittää skenaariot |
| Mikä on pahin seuraus? | Tietovuoto tai maksuhäiriö | Määrittää prioriteetin |
| Mitä kontrollia tarvitaan? | Salaus, käyttöoikeudet, auditointi | Määrittää toteutuksen |
| Mikä on jäännösriski? | Hyväksytty riski dokumentoidaan | Määrittää vastuun |

## Vaihtoehtojen vertailu

Arkkitehtuurivaihtoehtoja verrataan kriteereillä, ei mieltymyksillä. Valitse etukäteen 4–6 kriteeriä, kuten kustannus, toimitusaika, luotettavuus, ylläpidettävyys, tietoturva ja skaalautuvuus. Arvioi jokainen vaihtoehto samalla asteikolla ja kirjaa oletukset näkyviin.

| Kriteeri | Vaihtoehto A | Vaihtoehto B | Painoarvo |
| :--- | :--- | :--- | :--- |
| Toimitusaika | 3 kuukautta | 6 kuukautta | Korkea |
| Käyttökustannus | Matala | Korkea | Keskitaso |
| Ylläpidettävyys | Heikko | Vahva | Korkea |
| Skaalautuvuus | Rajallinen | Erinomainen | Keskitaso |
| Riskitaso | Korkea | Matala | Korkea |

Vertailu ei tee päätöstä puolestasi, mutta se tekee päätöksestä läpinäkyvän. Kun kerrot, miksi valitsit vaihtoehdon B, voit viitata kriteereihin etkä mielipiteeseen. Tämä on erityisen tärkeää, kun päätös on epäsuosittu.

## Tuotestrategia ja mittarit

Tuotestrategia yhdistää käyttäjätarpeen, liiketoimintatavoitteen ja teknisen todellisuuden. Roadmap ei ole lupaus jokaisesta ominaisuudesta. Se on priorisoitu suunnitelma, jota päivitetään, kun tieto lisääntyy.

| Käsite | Merkitys | Esimerkki |
| :--- | :--- | :--- |
| north-star metric | Päätavoitemittari | Weekly active teams using the workflow |
| opportunity cost | Vaihtoehtoiskustannus | Tämä ominaisuus siirtää mobiilityötä |
| adoption | Käyttöönotto | 60 percent of accounts activated the feature |
| retention | Pysyvyys | 30-day retention increased by 5 points |
| measurable outcome | Mitattava tulos | Support tickets per 1,000 orders |
| leading indicator | Ennakoiva mittari | Trial-to-paid conversion |
| lagging indicator | Jälkikäteinen mittari | Quarterly revenue |

Mittari ei ole sama kuin tavoite. `Increase engagement` on tavoite, mutta ei mittari. `Increase weekly active teams by 10 percent` on mitattava. Hyvä mittari on täsmällinen, seurattava ja vaikutettavissa. Huono mittari kasvaa ilman, että asiakas hyötyy.

| Huono mittari | Miksi huono | Parempi mittari |
| :--- | :--- | :--- |
| Page views | Kasvaa ilman arvoa | Activated accounts |
| Number of features | Mittaa tuotantoa, ei hyötyä | Feature adoption |
| Tickets closed | Voi laskea laatua | First-contact resolution |
| Time spent in app | Voi tarkoittaa vaikeutta | Task completion rate |

Kun kaksi tavoitetta ovat ristiriidassa, nimeä trade-off ääneen. `Nopea kasvu vaatii räätälöintejä, jotka vaikeuttavat ylläpitoa` on rehellinen kuvaus. Sen jälkeen päätä, kumpi on tärkeämpi juuri nyt ja mitä se maksaa. Päätöstä ei tarvitse piilottaa tekniseen kieleen.

!!! tip "Muistisääntö"
    Hyvä strategia kertoo myös, mitä ei tehdä. Jos kaikki on prioriteetti, mikään ei ole. Kirjoita ylös yksi asia, jota et tee tänä vuonna, ja perustele se.

## Harjoitus

Valitse kaksi kuvitteellista arkkitehtuurivaihtoehtoa samaan ongelmaan. Määritä viisi vertailukriteeriä ja arvioi vaihtoehdot asteikolla 1–5. Kirjoita 200 sanan perustelu, jossa valitset toisen ja kerrot, mitä riskejä valintaan liittyy.

Kirjoita sen jälkeen tekninen velkakirjaus: mikä velka on, miksi se syntyi, mitä se maksaa nyt ja miten se maksetaan takaisin. Käytä vähintään kolmea oppitunnin käsitettä.

Valmistele lopuksi tuotepäätös, jossa nopea kasvu ja ylläpidettävyys ovat ristiriidassa. Nimeä north-star metric, kaksi vaihtoehtoa, opportunity cost ja suositus. Perustele, miksi valinta on oikea juuri nyt.

## Työelämän sovellus

Esitä 5 minuutin tekninen strategia johtoryhmälle. Kerro yksi arkkitehtuuriperiaate, yksi merkittävä tekninen velka, yksi tietoturvariski ja yksi ehdotus seuraavalle vuodelle. Käytä kustannuksen, riskin ja liiketoimintavaikutuksen kieltä.

Vastaa sen jälkeen kysymyksiin `What is the cost of doing nothing?`, `What is the biggest risk?` ja `How will you measure success?`. Vastaa rehellisesti myös silloin, kun et ole varma. Tämä harjoitus valmentaa C1-näytön teknistä strategiaesitystä. (SRC-0001#moduuli-37)

## Yhteenveto

Arkkitehtuuriperiaatteet ohjaavat päätöksiä ja rajaavat vaihtoehtoja. Tekninen velka on näkyväksi tehty valinta, jonka takaisinmaksusta päätetään. Tietoturva on ominaisuus, jota arvioidaan uhkamallin kautta. Vaihtoehtoja verrataan etukäteen sovituilla kriteereillä. Tuotestrategia yhdistää mittarin, käyttäjätarpeen ja liiketoimintavaikutuksen.

Seuraavassa oppitunnissa keskitymme johtotason viestintään, tekniseen dokumentaatioon ja C1-näyttöön.
