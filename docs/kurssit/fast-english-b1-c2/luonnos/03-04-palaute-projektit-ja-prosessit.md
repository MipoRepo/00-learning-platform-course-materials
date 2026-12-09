---
id: 03-04-palaute-projektit-ja-prosessit
title: Palaute, projektin tila ja ketterät prosessit
module: 03-b2-rakentaminen
language: fi
status: hyväksytty
sources: [SRC-0001#moduuli-21, SRC-0001#moduuli-22, SRC-0001#moduuli-23]
---

## Tavoite

Tämän oppitunnin jälkeen osaat antaa ja vastaanottaa palautetta rakentavasti myös vaikeissa tilanteissa. Osaat kertoa projektin tilasta, riippuvuuksista, riskeistä ja vaihtoehdoista sekä perustella priorisoinnin. Osaat käyttää Agile- ja Scrum-sanastoa tilanteissa etkä vain määritelminä. (SRC-0001#moduuli-21)

Työelämän vaikeimmat keskustelut eivät yleensä johdu kielestä vaan sävystä. Kun sanot saman asian hyökkäävästi, vastaanottaja puolustautuu eikä kuule sisältöä. Kun sanot sen havaintona ja pyyntönä, yhteistyö säilyy.

## Rakentava palaute

Palaute etenee kolmessa vaiheessa: havainto, vaikutus ja pyyntö. Havainto on konkreettinen ja kuvattu ilman tulkintaa. Vaikutus kertoo, miksi asialla on merkitystä. Pyyntö kertoo, mitä toivot seuraavaksi.

| Vaihe | Esimerkki | Vältä |
| :--- | :--- | :--- |
| Havainto | I noticed the last two reports arrived after the deadline. | You are always late. |
| Vaikutus | This delayed the customer review. | You don’t care about the team. |
| Pyyntö | Could we agree on a check-in on Wednesday? | You must try harder. |

Suora palaute ei ole sama kuin epäkohtelias palaute. Voit olla suora: `The current approach is not working, and we need to change it`. Tärkeintä on, että sanot havainnon, et luonnehdi henkilöä. `This approach is not working` arvioi työtä. `You are not working` arvioi ihmistä.

| Suora ja hyökkäävä | Suora ja rakentava |
| :--- | :--- |
| Your code is a mess. | The code is hard to review because the functions are very long. |
| You never listen. | I’m not sure my point came across. Could I explain it again? |
| This is unacceptable. | This does not meet the agreed quality bar. Let’s discuss how to fix it. |
| You missed the deadline again. | The deadline slipped again. What support do you need? |

Palautteen vastaanottaminen on yhtä tärkeää. Kuuntele ensin loppuun, kysy tarkennus ja vastaa vasta sitten. Älä puolustaudu heti. `Thank you for telling me. Could you give me an example?` antaa sinulle aikaa ymmärtää ja osoittaa, että otat palautteen vakavasti.

## Vaikeat tilanteet ja huolen ilmaisu

Kun esität huolen, sido se työhön ja tavoitteeseen. Älä esitä sitä henkilökohtaisena arviona. `My concern is that the current scope will not fit the sprint` on ammatillinen huoli. `I don’t like this plan` on mielipide ilman perustelua.

| Tilanne | Ilmaus | Seuraava askel |
| :--- | :--- | :--- |
| Laatu ei vastaa sovittua | The delivery does not meet the agreed quality bar. | Agree on a correction plan. |
| Aikataulu on epärealistinen | I’m concerned that the timeline leaves no room for testing. | Re-estimate the scope. |
| Viestintä on epäselvää | I’m not sure I understand the decision. Could you clarify the rationale? | Document the decision. |
| Roolit ovat epäselvät | Who is responsible for the final approval? | Name an owner. |
| Odotukset eroavat | I think we have different expectations about the scope. | Write down the agreed scope. |

Diplomaattisuus ei tarkoita asian pehmentämistä olemattomaksi. Se tarkoittaa, että jätät toiselle tilan korjata tilanne. `Could we agree on…?` on sekä kohtelias että sitova. Se olettaa, että ratkaisu löytyy yhdessä.

## Projektin tila ja priorisointi

Projektin tilannekuva vastaa neljään kysymykseen: missä ollaan, mikä on seuraava askel, mikä estää ja mitä päätöksiä tarvitaan. Pelkkä prosenttiluku ei riitä. `We are at 70 percent` ei kerro, onko jäljellä oleva työ helppoa vai vaikeaa.

| Käsite | Merkitys | Esimerkki |
| :--- | :--- | :--- |
| dependency | riippuvuus | The release depends on the identity team’s API. |
| risk | riski | The vendor may miss the integration deadline. |
| mitigation | lievennys | We can use a manual fallback for the first week. |
| scope | laajuus | The scope includes SSO but not SCIM. |
| trade-off | kompromissi | Faster delivery means less test coverage. |
| blocker | este | The missing certificate blocks the deployment. |

Priorisointi on valintaa. Kun perustelet järjestyksen, kerro kriteeri: vaikutus asiakkaaseen, riski, kustannus vai riippuvuus. `This is the highest priority because it blocks the payment release` on perustelu. `This is important` ei ole.

| Prioriteetti | Perustelu | Milloin valitaan |
| :--- | :--- | :--- |
| Kriittinen | Estää julkaisun tai aiheuttaa tietoturvariskin | Aina ensin |
| Korkea | Vaikuttaa suoraan asiakkaan ydintoimintoon | Jos kriittisiä ei ole |
| Normaali | Parantaa laatua tai tehokkuutta | Kapasiteetin mukaan |
| Matala | Kosmeettinen tai harvinainen | Siirretään tarvittaessa |

## Ketterät prosessit käytännössä

Scrum-sanasto on helppo opetella ulkoa, mutta vaikeampaa käyttää luontevasti. Tärkeintä on ymmärtää, mitä kukin tilaisuus tuottaa. Sprint planning tuottaa suunnitelman. Daily kertoo esteet. Retrospective tuottaa kokeilun. Refinement tarkentaa työjonoa.

| Tilaisuus | Tarkoitus | Hyödyllinen ilmaus |
| :--- | :--- | :--- |
| Sprint planning | Sopia sprintin tavoite ja työ | What is the sprint goal? |
| Daily | Jakaa tilanne ja esteet | What is blocking you? |
| Refinement | Tarkentaa backlogia | Is this small enough to estimate? |
| Review | Näyttää tulos sidosryhmille | This is what we delivered. |
| Retrospective | Parantaa tapaa tehdä työtä | What should we try next sprint? |
| Incident review | Löytää juurisyy | What was the root cause? |

Retrospektiivissä tärkeintä on sopia yhdestä konkreettisesta kokeilusta. `We should communicate better` ei ole kokeilu. `We will add a five-minute blocker round to every daily for two weeks` on kokeilu, jonka voi arvioida.

!!! tip "Muistisääntö"
    Palaute, riski ja retrospektiivi tarvitsevat aina seuraavan askeleen. Ilman omistajaa ja päivämäärää hyvä keskustelu unohtuu.

## Harjoitus

Kirjoita kolme palautetta, jotka muutat rakentaviksi. Käytä jokaisessa havainto, vaikutus ja pyyntö. Älä käytä sanoja `always`, `never` tai `unacceptable` ilman konkreettista esimerkkiä.

Kirjoita sen jälkeen 150 sanan tilanneraportti projektista, joka on myöhässä. Kerro nykytila, syy, vaikutus, riski ja uusi suunnitelma. Käytä vähintään neljää oppitunnin käsitettä, kuten `dependency`, `mitigation`, `scope` ja `trade-off`.

Valmistele lopuksi retrospektiivin puheenvuoro: yksi asia, joka toimi, yksi asia, joka ei toiminut, ja yksi kokeilu seuraavalle sprintille. Perustele kokeilu yhdellä lauseella.

## Työelämän sovellus

Simuloi palautekeskustelu, jossa toimitus ei vastaa sovittua laatua. Aloita havainnolla, kerro vaikutus asiakkaaseen ja kysy, mitä tukea toinen tarvitsee. Älä syytä. Sovi korjaussuunnitelma, jossa on tekijä ja päivämäärä.

Pidä sen jälkeen lyhden tilannepäivitys, jossa nimeät yhden riippuvuuden, yhden riskin ja yhden lievennyksen (noin 180 sanaa). Kerro, mitä päätöstä tarvitset ja keneltä. Tämä harjoitus valmentaa B2-näytön priorisointia ja vaikean tilanteen käsittelyä. (SRC-0001#moduuli-22)

## Arviointikriteerit

| Kohde | Kriteeri | Sidottu oppitunnin tavoitteisiin |
| :--- | :--- | :--- |
| Rakenne | Havainto, vaikutus, pyyntö | Rakentava palaute |
| Sanasto | Riippuvuudet, riskit, lieventymät | Projektin tilan käsittely |
| Viestintä | Huolen sitominen työhön | Kohtelias palaute |

## Yhteenveto

Rakentava palaute etenee havainnosta vaikutukseen ja pyyntöön. Huoli kannattaa sitoa työhön, ei henkilöön. Projektin tila kertoo, missä ollaan, mikä estää ja mitä päätetään. Priorisointi tarvitsee kriteerin. Ketterä prosessi tuottaa päätöksiä ja kokeiluja, ei vain kokouksia.

Seuraavassa oppitunnissa siirrymme tekniseen keskusteluun, tuotteeseen, asiakasviestintään ja B2-näyttöön.
