---
id: 04-03-kirjoittaminen-johtaminen-ja-neuvottelu
title: C1-kirjoittaminen, muutosviestintä ja neuvottelu
module: 04-c1-saavuttaminen
language: fi
status: luonnos
sources: [SRC-0001#moduuli-34, SRC-0001#moduuli-35, SRC-0001#moduuli-36]
estimated_minutes: 60
---

## Tavoite

Tämän oppitunnin jälkeen osaat kirjoittaa täsmällisen ja hyvin jäsennellyn C1-tason tekstin, kuten päätösmuistion tai strategisen ehdotuksen. Osaat viestiä muutoksesta niin, että kuulija ymmärtää syyn, vaikutuksen ja seuraavan askeleen. Osaat myös neuvotella intressien pohjalta, käsitellä vastustusta ja säilyttää yhteistyösuhteen. (SRC-0001#moduuli-34)

Johtaminen on kieltä. Muutos epäonnistuu usein siksi, että sen syytä ei selitetä ymmärrettävästi. Neuvottelu epäonnistuu siksi, että osapuolet neuvottelevat kannoista eivätkä tarpeista. C1-tasolla sinun pitää hallita sekä kirjallinen että suullinen vaikuttaminen.

## C1-kirjoittaminen

C1-teksti on tiivis, täsmällinen ja lukijalle suunnattu. Se ei näytä kaikkea, mitä tiedät, vaan sen, mitä lukijan pitää tietää päättääkseen. Päätösmuistio on hyvä esimerkki: se alkaa päätöksellä, perustelee sen ja kertoo seuraukset.

| Osa | Tehtävä | Esimerkki |
| :--- | :--- | :--- |
| Executive summary | Tiivistää päätöksen ja suosituksen | We recommend a phased migration starting in Q2. |
| Tausta | Kertoo miksi päätös tarvitaan | Release lead time has doubled in six months. |
| Vaihtoehdot | Esittää realistiset vaihtoehdot | Full rewrite, phased migration or no change. |
| Arvio | Vertaa kustannusta, riskiä ja hyötyä | Phased migration balances risk and delivery speed. |
| Suositus | Kertoo selkeän kannan | We recommend the phased migration. |
| Seuraukset | Kertoo vaikutuksen ja seuraavan askeleen | Two teams will need temporary capacity in Q2. |

Tiiviys syntyy siitä, että poistat toiston ja tarkennat väitteet. `The system is quite slow and does not work very well` on epämääräinen. `The checkout API responds in 1.8 seconds at the 95th percentile` on täsmällinen. Mittari tekee väitteestä tarkistettavan.

| Epämääräinen | Täsmällinen |
| :--- | :--- |
| We have many issues. | We have three open P1 incidents. |
| The team is busy. | The team has 20 percent unplanned work this sprint. |
| Customers are unhappy. | Support tickets about checkout increased by 30 percent. |
| The release was late. | The release slipped by four working days. |
| It will take some time. | The migration will take two sprints. |

## Muutosviestintä

Muutosviesti vastaa neljään kysymykseen: miksi muutos tehdään, mitä muuttuu, mitä ei vielä tiedetä ja miten edetään. Jos yksikin puuttuu, kuulija täyttää aukon omalla tulkinnallaan, usein negatiivisella.

| Kysymys | Mitä kerrot | Esimerkki |
| :--- | :--- | :--- |
| Miksi? | Syy ja hyöty | We need to reduce release risk before the peak season. |
| Mitä muuttuu? | Konkreettinen vaikutus | Two teams will move to a shared release train. |
| Mitä ei tiedetä? | Rehellinen epävarmuus | The exact schedule will be confirmed in two weeks. |
| Miten edetään? | Seuraava askel ja tuki | We will hold a Q&A on Thursday and publish a FAQ. |

Epävarmuuden myöntäminen ei heikennä johtajuutta. Se vahvistaa luottamusta, jos samalla kerrot, miten asia selvitetään. `We don’t know yet, but we will decide by Friday` on parempi kuin tekaistu varmuus. Ihmiset sietävät epävarmuutta, jos he tietävät, milloin tietoa tulee.

| Heikko muutosviesti | Vahva muutosviesti |
| :--- | :--- |
| We are reorganising to improve efficiency. | We are combining two teams to reduce handoffs in the release process. |
| There will be some changes. | The release schedule will move from weekly to biweekly. |
| We will share more later. | We will share the final plan on 15 May. |
| This will be good for everyone. | This reduces risk, but it will require temporary extra work. |

Fasilitointi on muutosviestinnän jatke. Hyvä fasilitaattori ei kerro vastausta vaan auttaa ryhmää löytämään sen. Hän kysyy, tiivistää ja varmistaa, että jokainen on tullut kuulluksi. `What would success look like for you?` avaa keskustelun. `Let me check that I understood you correctly` estää väärinymmärryksen.

## Neuvottelu ja konfliktinratkaisu

Neuvottelussa on kaksi tasoa: kanta ja intressi. Kanta on se, mitä osapuoli sanoo haluavansa. Intressi on se, miksi hän haluaa sen. `We need the feature by June` on kanta. `We need to show progress to the board in June` on intressi. Intressin löytäminen avaa ratkaisuja, joita kanta ei paljasta.

| Kanta | Mahdollinen intressi | Ratkaisu |
| :--- | :--- | :--- |
| We need the full feature by June. | Näyttää edistymistä hallitukselle | Toimita ydintoiminto kesäkuussa, loput myöhemmin |
| We cannot change the scope. | Pelko aikataulun pettämisestä | Sovi kiinteä vaiheistus ja välitavoitteet |
| We need more testing. | Laatuvastuu ja maineriski | Rajaa julkaisua ja lisää automaatiota |
| We need a lower price. | Budjettirajoite | Muuta laajuutta tai maksuaikataulua |

Neuvottelijan tärkein taito on kysyminen. `What would make this work for you?` ja `What is the consequence if we don’t decide today?` paljastavat prioriteetit. Älä hyväksy ensimmäistä ehdotusta, mutta älä myöskään torju sitä. `I can work with that if we adjust the timeline` pitää keskustelun liikkeessä.

| Vaihe | Ilmaus | Tarkoitus |
| :--- | :--- | :--- |
| Avaa | What would a good outcome look like for you? | Selvitä intressi |
| Rajaa | What is non-negotiable? | Tunnista rajat |
| Tarjoa | We could offer X in exchange for Y. | Luo vaihtokauppa |
| Testaa | How would that work for your team? | Varmista realistisuus |
| Myönnä | I can accept that if… | Jousta ehdollisesti |
| Sulje | Let’s confirm what we agreed. | Kirjaa lopputulos |

Konfliktinratkaisussa tavoite ei ole voitto vaan toimiva ratkaisu. Jos toinen osapuoli kokee häviävänsä, sopimus ei kestä. Siksi hyvä neuvottelija etsii ratkaisun, jossa molemmat voivat perustella lopputuloksen omalle yhteisölleen.

!!! warning "Yleinen virhe"
    Älä neuvottele vain kannoista. Jos molemmat toistavat vaatimuksiaan, keskustelu jumittuu. Kysy `miksi` ja `mitä seuraa, jos emme sovi`. Se avaa intressit ja mahdollistaa kompromissin.

## Harjoitus

Kirjoita 250–300 sanan päätösmuistio, jossa on tiivistelmä, tausta, kaksi vaihtoehtoa, arvio, suositus ja seuraukset. Käytä vähintään kolmea täsmällistä mittaria. Vältä sanoja `quite`, `many` ja `some` ilman lukua tai rajausta.

Kirjoita sen jälkeen muutosviestin runko: miksi, mitä muuttuu, mitä ei tiedetä ja miten edetään. Pidä se 150 sanassa. Lue se ääneen ja tarkista, kuulostaako se rehelliseltä vai kierrätetyltä.

Valmistele lopuksi neuvottelu, jossa vastapuoli vaatii laajempaa toimitusta kuin aikataulu sallii. Kirjoita itsellesi kolme kysymystä intressien selvittämiseksi ja kaksi mahdollista vaihtokauppaa. Älä kirjoita valmista vastausta.

## Työelämän sovellus

Pidä 4 minuutin muutospuhe tiimille. Kerro, miksi prioriteetit muuttuvat, mitä se tarkoittaa jokaisen työlle ja mitä ei vielä tiedetä. Vastaa sen jälkeen kolmeen vaikeaan kysymykseen: `Does this affect our jobs?`, `Why now?` ja `What if the plan fails?`.

Vastaa rehellisesti etkä lupaa enempää kuin voit. Jos et tiedä, kerro, milloin ja miten selvität. Tämä harjoitus valmentaa C1-näytön johtotason viestintää ja muutoksen käsittelyä. (SRC-0001#moduuli-35)

## Yhteenveto

C1-kirjoittaminen on tiivistä ja lukijalähtöistä. Päätösmuistio alkaa päätöksellä ja päättyy seurauksiin. Muutosviesti kertoo syyn, vaikutuksen, epävarmuuden ja seuraavan askeleen. Neuvottelussa etsitään intressejä, ei vain kantoja. Konfliktin tavoite on toimiva ratkaisu, joka kestää molempien arvioinnin.

Seuraavassa oppitunnissa käsittelemme teknistä strategiaa, arkkitehtuuria ja tuotejohtamista.
