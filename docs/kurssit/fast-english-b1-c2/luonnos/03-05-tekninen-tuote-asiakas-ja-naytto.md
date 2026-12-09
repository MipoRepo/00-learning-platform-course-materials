---
id: 03-05-tekninen-tuote-asiakas-ja-naytto
title: Tekninen keskustelu, tuote, asiakas ja B2-näyttö
module: 03-b2-rakentaminen
language: fi
status: hyväksytty
sources: [SRC-0001#moduuli-24, SRC-0001#moduuli-25, SRC-0001#moduuli-26, SRC-0001#moduuli-27, SRC-0001#moduuli-28]
---

## Tavoite

Tämän oppitunnin jälkeen osaat selittää teknisiä valintoja eri yleisöille ja käsitellä niiden hyötyjä ja haittoja. Osaat yhdistää käyttäjätarpeet, tuotteen valinnat ja liiketoimintavaikutukset. Osaat selvittää asiakkaan vaatimuksia, hallita odotuksia ja esitellä ratkaisun. Lopuksi yhdistät nämä taidot B2-tason työelämän näyttöön. (SRC-0001#moduuli-24)

B2-tasolla sinun pitää pystyä puhumaan samasta asiasta eri tavalla eri kuulijoille. Kehittäjälle kerrot toteutuksesta. Tuotepäällikölle kerrot vaikutuksesta. Asiakkaalle kerrot hyödystä ja rajoitteista. Sisältö on sama, näkökulma vaihtuu.

## Tekninen keskustelu

Tekninen selitys alkaa ongelmasta ja päättyy valintaan. Älä aloita työkaluista. `We chose Kafka` ei kerro mitään, jos kuulija ei tiedä, mitä ongelmaa ratkaistiin. Aloita: `We needed to process events reliably during traffic spikes`.

| Käsite | Merkitys | Esimerkkilause |
| :--- | :--- | :--- |
| latency | viive | The new cache reduced latency by 40 percent. |
| throughput | läpimeno | The service handles 2,000 requests per second. |
| scalability | skaalautuvuus | The design scales horizontally. |
| maintainability | ylläpidettävyys | Clear modules improve maintainability. |
| constraint | rajoite | The budget limits the number of environments. |
| trade-off | kompromissi | We traded simplicity for flexibility. |
| reliability | luotettavuus | Retries improve reliability but add complexity. |
| observability | havaittavuus | Logs and metrics improve observability. |

Hyvä tekninen perustelu kertoo myös, mitä vaihtoehdosta luovuttiin. `We chose a managed queue because it reduces operational work, but it increases vendor dependency`. Tämä lause osoittaa, että ymmärrät valinnan seuraukset.

| Kysymys | Hyvä vastaus | Heikko vastaus |
| :--- | :--- | :--- |
| Why this approach? | It reduces latency and keeps the team’s operational load low. | It’s the best. |
| What are the risks? | Vendor lock-in and limited customization. | There are no risks. |
| What did you consider? | A self-hosted queue and a managed service. | Nothing else. |
| What does it cost? | About 15 percent more per month, but less maintenance. | I don’t know. |
| How do you measure success? | P95 latency and incident rate. | It feels faster. |

## Tuote ja liiketoiminta

Tuotetyö yhdistää käyttäjän tarpeen, teknisen toteutuksen ja liiketoiminnan tavoitteen. Pelkkä ominaisuus ei riitä. Pitää tietää, mitä ongelmaa se ratkaisee ja miten vaikutus mitataan.

| Käsite | Merkitys | Esimerkki |
| :--- | :--- | :--- |
| user need | käyttäjätarve | Users need to export reports without support. |
| roadmap | tiekartta | The roadmap prioritises self-service features. |
| discovery | tarpeen selvittäminen | Discovery interviews revealed a onboarding problem. |
| metric | mittari | Activation rate is the primary metric. |
| retention | asiakaspysyvyys | Retention improved after the redesign. |
| adoption | käyttöönotto | Adoption reached 60 percent in three months. |
| outcome | vaikutus | The outcome was fewer support tickets. |
| opportunity cost | vaihtoehtoiskustannus | Choosing this feature delays the mobile rewrite. |

Kun perustelet roadmap-valintaa, kerro sekä hyöty että hinta. `This feature improves retention, but it delays the migration by one quarter`. Tämä on rehellinen ja päätöksentekoa tukeva lause. Pelkkä hyötyjen luettelo ei auta johtajaa valitsemaan.

## Asiakas- ja sidosryhmäviestintä

Asiakkaan kanssa tärkeintä on selvittää tarve ennen ratkaisua. Avoin kysymys tuottaa enemmän tietoa kuin kyllä/ei-kysymys. `What are you trying to achieve?` on parempi kuin `Do you need this feature?`.

| Tarkoitus | Ilmaus | Huomio |
| :--- | :--- | :--- |
| Tarpeen selvitys | What problem are you trying to solve? | Avoin kysymys |
| Rajaus | Which users are affected? | Kohderyhmä |
| Prioriteetti | What happens if this is delayed? | Vaikutus |
| Odotusten hallinta | That is feasible, but it requires a phased rollout. | Rehellinen rajoite |
| Vaihtoehto | A workaround would be to use the export API. | Tilapäinen ratkaisu |
| Sopimus | Let me confirm what we agreed on. | Kirjaa päätös |

Kun ratkaisu ei täytä kaikkia toiveita, älä sano pelkkää `no`. Kerro, mikä on mahdollista nyt, mikä myöhemmin ja mitä se vaatii. `We can support single sign-on in the first release; role-based access will follow in the next phase` on selkeä ja uskottava.

## Esitys ja demo

Esitys rakentuu yhdestä ydinsanomasta. Kaikki muu tukee sitä. Demo ei ole ominaisuuksien kierros, vaan tarina siitä, miten käyttäjän ongelma ratkeaa. Näytä aluksi ongelma, sitten ratkaisu ja lopuksi vaikutus.

| Vaihe | Tehtävä | Ilmaus |
| :--- | :--- | :--- |
| Aloitus | Herätä kiinnostus | Today I’ll show how we reduced checkout failures. |
| Ongelma | Kuvaa lähtötilanne | Users abandoned the cart when payment timed out. |
| Ratkaisu | Näytä ratkaisu | Let me walk you through the new flow. |
| Näyttö | Todista vaikutus | Failure rate dropped from 8 to 2 percent. |
| Rajoite | Kerro rehellisesti | This does not cover guest checkout yet. |
| Ydinsanoma | Tiivistä | The key takeaway is faster recovery, not more features. |

Demo kannattaa harjoitella ilman verkkoa ja ilman valmiita käyttäjiä. Näytä vain se polku, joka tukee ydinsanomaa. Jos jokin menee pieleen, älä selitä pitkään. Sano `Let me show the fallback` ja jatka.

## B2-integroitu työelämän näyttö

B2-näyttö yhdistää viisi osaa: kokous, tekninen selitys, priorisointi, asiakasviesti ja kirjallinen yhteenveto. Arvioinnissa kiinnitetään huomiota sujuvuuteen, perusteluun, rekisteriin ja kykyyn reagoida kysymyksiin.

| Osio | Tehtävä | Arviointikohde |
| :--- | :--- | :--- |
| Kokous | Päätöksen valmistelu | Ehdotus, täsennys, yhteenveto |
| Tekninen selitys | Valinnan perustelu | Hyödyt, haitat ja vaihtoehdot |
| Priorisointi | Kolmen tehtävän järjestys | Kriteeri ja vaikutus |
| Asiakasviesti | Odotusten hallinta | Selkeys ja rehellisyys |
| Yhteenveto | Päätösmuistio | Rakenne, vastuut ja jatko |

Näytön jälkeen arvioi itseäsi kolmella kysymyksellä: pystyinkö perustelemaan valinnan, käsittelinkö vastaväitteen ja jäikö kuulijalle selkeä seuraava askel. Jos jokin jäi epäselväksi, se on seuraavan harjoituksen aihe.

## Harjoitus

Kirjoita 200 sanan tekninen perustelu yhdelle arkkitehtuurivalinnalle. Kerro ongelma, vaihtoehdot, valinta, hyödyt, haitat ja mittari, jolla onnistumista seurataan. Käytä vähintään kuutta oppitunnin käsitettä.

Valmistele sen jälkeen lyhden demon yhdelle ominaisuudelle (noin 300 sanaa). Kirjoita viiden vaiheen runko: ongelma, ratkaisu, näyttö, rajoite ja ydinsanoma. Harjoittele se ääneen ilman dioja. Pyri siihen, että kuulija ymmärtää ydinsanoman ensimmäisen osan aikana.

Kirjoita lopuksi asiakassähköposti, jossa ratkaisu ei täytä kaikkia toiveita. Kerro, mikä on mahdollista nyt, mikä siirtyy ja mitä se vaatii. Käytä vähintään kahta kohteliasta rajausta.

## Työelämän sovellus

Simuloi asiakastapaaminen, jossa asiakas haluaa ominaisuuden, joka ei ole vielä toteutettavissa. Selvitä ensin tarve, sitten rajaus ja lopuksi vaihtoehto. Älä lupaa aikataulua, jota et voi pitää. Käytä ilmauksia `That is feasible`, `That would require` ja `A workaround would be`.

Kirjoita tapaamisen jälkeen 150 sanan yhteenveto asiakkaalle. Toista sovitut asiat, avoimet kysymykset ja seuraava askel. Tämä on B2-näytön asiakasviestinnän ydin: selkeys, rehellisyys ja konkreettinen jatko. (SRC-0001#moduuli-28)

## Arviointikriteerit

| Kohde | Kriteeri | Sidottu oppitunnin tavoitteisiin |
| :--- | :--- | :--- |
| Rakenne | Ongelma → ratkaisu → vaikutus | Teknisen valinnan perustelu |
| Sanasto | Käsitteet kuten latency, throughput, trade-off | Teknisen keskustelun kieli |
| Viestintä | Asiakaslähtöinen, rehellinen rakenne | Odotusten hallinta |

## Yhteenveto

Tekninen selitys alkaa ongelmasta ja päättyy valintaan, jonka hyödyt ja haitat tunnistat. Tuotetyö yhdistää käyttäjätarpeen, toteutuksen ja mitattavan vaikutuksen. Asiakasviestinnässä selvitä tarve ennen ratkaisua ja kerro rajoitteet rehellisesti. Demo rakentuu yhden ydinsanoman ympärille.

Seuraavassa moduulissa siirrymme C1-tasolle: täsmälliseen kieleen, vivahteisiin ja vaativaan argumentointiin.
