# CMC100 · Evidenzprüfung vom 8. Dezember 2026

**7,4/10 · PARTIAL_RESEARCH.** Alle 100 Identitäten wurden einzeln recherchiert. Alle haben im angereicherten Replay substanziellen Einzelkontext, 30 haben einen substanziellen Beleg mit exaktem Veröffentlichungszeitpunkt innerhalb von sieben Tagen. Die größte Lücke ist die unabhängige Bestätigung der konkreten Vorgänge.

## Vergleich unter identischen Bedingungen

Marktaufnahme 05:23:28 UTC, Produktionsstichtag 05:30:08 UTC, Rechercheabschluss 2026-12-08T12:49:42.113Z. Das später aktualisierte `docs/latest.json` wurde für diesen Vergleich durch die zum Manifest gehörende Git-Version ersetzt. Das originale [Produktionsartefakt](https://github.com/SnakU4/crypto-market-data/actions/runs/47994076813) enthält 11.177 Zeilen. Der unveränderte kanonische Nenner umfasst 10.954, die 223 adaptiven Follow-ups sind im vollständigen Export erhalten. SHA-256 des Exports: `7b148071089adc6749e6fbc84ee6aa7cc54722330f61dc5c0f0d19ad2f40f219`.

| Messgröße | Produktionsdaten | Gleicher Export mit den 30 vorhandenen manuellen Einträgen | Mit diesem Durchlauf |
|---|---:|---:|---:|
| Kanonische Quellenzeilen | 10.954 | 10.972 | 11.007 |
| Davon mit substanziellem Text | 2.518 | 2.536 | 2.569 |
| Anteil | 22,99 % | 23,11 % | 23,34 % |
| Coins mit substanziellem Einzelkontext | 82 | 97 | 100 |
| Coins mit exakt datiertem substanziellen Beleg in 7 Tagen | 29 | 29 | 30 |
| Innerhalb von 72 h / 24 h, jeweils am Reviewstichtag | 26 / 21 | 26 / 21 | 27 / 21 |
| Ursprüngliches unabhängiges Kandidaten-Gate | 0/33 | 0/33 | 0/33 |

Die letzten beiden Spalten stammen aus einem Replay des exportierten vollständigen kanonischen Index mit den originalen Funktionen `load_manual_findings`, `deduplicate`, `has_additional_information` und `build_news_coverage`. Beide verwenden identische Capture-Daten und denselben späteren Stichtag. Das frühere 11:08-Replay baute den Korpus aus anderen Pipeline-Zwischenschritten neu auf und meldete 2.524/10.969. Seine Werte werden hier nicht als Ausgangspunkt eingesetzt. Alle 38 neuen Einträge (31 verschiedene Coins sowie globale und sektorale Quellen) wurden nach dem Produktionsstichtag beobachtet. Beim Wiederabspielen des ursprünglichen Stichtags sind **0/38** zulässig. Rundungen und Veröffentlichungstage wurden nicht in erfundene Uhrzeiten umgewandelt.

## Tatsächliche Rechercheabdeckung

- 100 exakte CMC-ID/Name/Symbol-Kombinationen, pro Coin sechs ausgeführte Suchfamilien: Tokenökonomie, Governance, Börsenmitteilungen, Sicherheitsvorfälle, Behörden/Gerichte und On-Chain-Daten. Drei zunächst fehlgeschlagene Abfragen wurden wiederholt. Pro Coin kam eine zeitlich fokussierte Suche hinzu. Die Treffer einer Datumsabfrage wurden auf ihr tatsächliches Dokumentdatum geprüft, soweit sie als Befund übernommen wurden.
- Im Suchprotokoll stehen 640 Einträge: 106 inhaltlich gelesene und als Suchbefund erfasste Dokumentzugriffe, 507 nur als Indexspur gewertete Treffer und 27 Zugriffsbeschränkungen. Mehrere Einträge können auf dasselbe Dokument verweisen. Jeder Coin hat mindestens einen dokumentierten Körpertextzugriff. Die 100 Einzelbefunde nennen Quelle, Reichweite und offene Frage. Geöffnete Navigationsseiten und zusätzlich abgerufene, nicht inhaltlich zugerechnete Treffer bringen keine zusätzlichen Lesepunkte.
- Alle 33 Kandidatenzeilen wurden mit Ursprungssnapshot erhalten. Für jede der 28 verschiedenen Coin/Quellen-Kombinationen wurde der Originalabruf versucht und separat nach Gegenbelegen gesucht. Fünf Zeilen überlappen kategorienübergreifend. 24/33 erreichten das formale Originaldokument- oder unabhängige Prüfniveau. Bei den übrigen wirken Snapshot-Oberflächen ohne lesbaren Abstimmungstext, unvollständige Dokumentfassungen oder ein lediglich sekundärer Ursprung begrenzend.
- **Eine** der 33 Zeilen erreicht das unabhängige semantische Prüfniveau: die Existenz des konkreten ATOM-Antrags zur Neukalibrierung der Emission pro Block. Für den Entwurf und den separat indexierten Abstimmungsdatensatz sind Quellen, Text-Hashes, Fassung und unterschiedliche Parameterwerte hinterlegt. Das bestätigt weder eine Verabschiedung noch veränderte Emissionen. Dieselbe Beweisgrenze gilt für die auf anderer Ebene verifizierten Chain-Beobachtungen.
- 38 neue Originalquellenbefunde wurden angehängt. Die bestehenden URL-/Deduplizierungsregeln liefern netto 35 zusätzliche kanonische Zeilen und 33 zusätzliche substanzielle Zeilen. Die DOT-Runtime-Mitteilung, der Gaia-Upgradeantrag und der VVV-Originalartikel waren bereits als URL enthalten. Die Original-Textmetrik wertet den neuen Morph-Vertragsabgleich und die BNB-Transaktionsreferenz trotz ihres fachlichen Nutzens nicht als substanzielle Textzeilen. Keine Sonderwertung dafür.
- Die drei bisherigen Einzelkontextlücken sind mit historischen Primärdokumenten geschlossen: Raydium-CLMM-Commit vom 6. März, SPX6900/USDT bei WEEX ab 23. September, ASTER/USD im Kraken-Marginangebot vom Februar. **AERO** ist der einzige zusätzliche Coin im strengen Sieben-Tage-Zähler. Für 70 Coins fehlt dort weiterhin ein Beleg.

[100 Einzelbefunde, 640 Suchprotokolle und 28 Quellenvergleiche](semantic_reviews/20261208T124908Z.json) · [Append-only-Quellenregister](findings.jsonl)

## Globale und sektorübergreifende Befunde

| Beobachtung | Wirtschaftliche Verbindung und Grenze |
|---|---|
| USA | Das BLS meldete für November vorläufig –6.000 Stellen außerhalb der Landwirtschaft und 4,0 % Arbeitslosigkeit; die Werte stammen aus verschiedenen Erhebungen. Die Fed tagt am 8./9. Dezember, der Entscheidungstermin liegt nach dem Stichtag. Die Daten gehören zum Zinsumfeld, eine unmittelbare Kapitalbewegung zu einem Coin ist nicht belegt. [BLS](https://www.bls.gov/news.release/archives/empsit_12042026.htm) · [Fed](https://www.federalreserve.gov/newsevents/2026-December.htm) |
| Euroraum und China | Eurostat schätzt die Novemberinflation auf 3,7 % nach 4,0 %. Chinas Währungsreserven fielen im November in USD von 3,405 auf 3,384 Billionen; in SZR stieg derselbe Posten. Eine Bewertungsänderung darf nicht als gleich hoher Liquiditätsabfluss gelesen werden. [Eurostat](https://ec.europa.eu/eurostat/web/products-euro-indicators/w/2-01122026-ap) · [SAFE, Monatstabelle](https://www.safe.gov.cn/en/file/file/20261207/98745280e8cf40f4a831a96e7230f13b.pdf) |
| Institutioneller Zugang und tatsächliche Käufe | Fidelity beantragte am 4. Dezember je ein Produkt für NEAR und HYPE mit Staking und Liquiditätsreserve für Rücknahmen. Es gibt hier keinen Nachweis von Produktzuflüssen. Dagegen meldete Strategy im 8-K für die Woche bis 6. Dezember tatsächlich 500 gekaufte BTC für rund 24,1 Mio. USD. Für den Kauf fehlt eine unabhängig zugeordnete Wallet. [NEAR S-1](https://www.sec.gov/Archives/edgar/data/2166606/000119312526488249/d195049ds1.htm) · [HYPE S-1](https://www.sec.gov/Archives/edgar/data/2166612/000119312526488243/d158538ds1.htm) · [Strategy](https://www.sec.gov/Archives/edgar/data/1050446/000119312526488929/mstr-20261207.htm) |
| Kryptografie und Infrastruktur | Die NSA bestätigt eingegangene Meldungen und einen beschleunigten Migrationsbedarf. Die gemeinsame Erklärung von OpenAI und Anthropic grenzt die Befunde gegenüber NISTs Post-Quantum-Standards ab. Dash veröffentlichte einen Fahrplan; Celestia beschreibt vorbereitete, per Governance aktivierbare Schutzmaßnahmen. Weder ein kompromittierter Bitcoin-Schlüssel noch ein dadurch ausgelöster Netzwerkausfall ist belegt. [NSA](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/) · [Gemeinsame Erklärung](https://openai.com/index/joint-statement-recent-advances-cryptography/) · [Dash](https://www.dash.org/blog/dash-post-quantum-cryptography/) · [Celestia](https://blog.celestia.org/celestias-transition-to-post-quantum-cryptography/) |
| Handelsplätze, Verwahrung und Recht | Gate Europe meldet Abschluss der AERO-Migration am eigenen Handelsplatz. Bybit EU bezeichnet unabhängig denselben neuen Base-Vertrag und das Verhältnis 1:1. KuCoin trennt die Terminierung von XMR-Handel und späterer Auszahlung. Die Canton-Stellungnahme des SEC-Stabs ist an die vorgetragenen Tatsachen und Teilnehmer gebunden. [Gate](https://www.gate.com/en-eu/announcements/article/228141) · [Bybit EU](https://announcements.bybit.eu/en-EU/article/bybit-eu-will-support-the-aerodrome-aero-token-migration--artfa2b6e0146d4/) · [KuCoin](https://www.kucoin.com/announcement/ae-kucoin-will-delist-xmr-on-2026-11-30) · [SEC](https://www.sec.gov/rules-regulations/no-action-interpretive-exemptive-letters/division-corporation-finance-no-action/canton-coin-110326) |

## Gegenprüfung und verbleibende Unsicherheiten

| Fall | Nachvollziehbares Prüfergebnis |
|---|---|
| ATOM | Der Autorenentwurf nennt vorläufig 5.542.000 Blöcke/Jahr. Valopers indexiert denselben Vorschlag als Nr. 1063 mit 5.600.000 statt bisher 4.360.000 und Abstimmungsende 11. Dezember. Die Anpassung würde bei sonst gleichen Parametern die Emission je Block senken. Der exakte Live-Stimmstand kann sich ändern. Drei direkte REST-Abrufe blieben unzugänglich. [Entwurf](https://forum.cosmos.network/t/proposal-draft-update-the-blocks-per-year-parameter-tokenomics-workstream-1-of-4/17664) · [Abstimmung](https://cosmos.valopers.com/proposals/1063) |
| BGB und ZRO | Morph identifiziert 0x389c…40b5 als CCIP-Vertrag und 0x55d1…3238 als Altvertrag. Das klärt den Widerspruch in der Bitget-Anleitung für die Identität; die Ausführung eines Wallet-Tauschs bleibt unbewiesen. Das nun lesbare LayerZero-Original nennt kumulativ 781 Mio. ZRO vor freiwilligen Neusperren per 20. November und 100 Mio. von der Foundation gestakte ZRO. Eine kumulative Menge klärt weder Empfänger noch den exakten November-Transfer. Auch bei ARB bleibt eine modellierte monatliche Tranche ohne zugehörigen Übertragungsnachweis. [Morph](https://blog.morph.network/bgb-ccip-token-migration-guide/) · [Bitget](https://www.bitgetapp.com/support/articles/12560603849567) · [LayerZero](https://www.layerzero.org/blog/reintroducing-zro) |
| BTT, JST und UNI | Hash des gespeicherten On-Chain-Artefakts geprüft. Zwei TRON-Transferlogs an die Nulladresse betreffen 21.621.611.510.729,6 BTT und 170.723.144 JST. Die sechs UNI-Governor-Abfragen für Nr. 96–101 melden Status 7 am finalisierten Ethereum-Block 0x195a7cb. Die fehlenden Receipts konnten auch über Etherscan und Blockscout nicht gelesen werden. Einzelne Calls zeigen weder nachgelagerte Gebührenänderungen noch veränderten Free Float. [On-Chain-Evidenz](20261208_chain_gap_evidence.json) · [Uniswap-Governor](https://developers.uniswap.org/docs/ecosystem/governance/technical-reference) |
| SHIB, LDO und CAKE | Der SHIB-Bericht beruft sich für 97,15 Mio. SHIB in 24 Stunden auf Shibburn. Weitere Artikel verwenden dieselben Daten. Bei LDO belegt der Forumsbot die verfehlte Beschlussfähigkeit des historischen NEST/stETH-Antrags, rund 1.300 LDO dafür und 29,4 Mio. dagegen. Zu CAKE berichtet Dexwatch eine Mehrheit von rund 71 % im Oktober. Unabhängig nachgerechnete Stimmgewichte oder die vollständige Implementierung auf allen Chains fehlen. [SHIB](https://u.today/shib-burn-activity-revives-with-3005-surge-after-shiba-inu-rare-lows) · [Lido](https://research.lido.fi/t/proposal-for-comprehensive-expense-optimization-and-nest-steth-buyback-parameter-restructuring/11921) · [CAKE](https://dexwatch.com/news/pancakeswap-flip-fee-vote-passes/) |
| Stichprobe Fehlalarme | Ein wiederentdeckter Venice-Text zum Emissionswechsel stammt vom 14. August **2025**. Zwei ATOM-Walletberichte belegen keinen Protokollverlust; einer nennt ausdrücklich einen möglichen Recovery-Transfer. Ein US-Gerichtstreffer mit „PI“ meint eine einstweilige Verfügung. Der KITE-Treffer zur Pharmafirma und der SUN-Treffer zur Hongkonger Handelsregisterfirma wurden verworfen. |
| Stichprobe Auslassungen | Weder der Fidelity-Antrag für NEAR noch der für HYPE oder der CRO-Antrag auf bis zu 50 Mrd. Reserve-Burn stehen im ursprünglichen 33er-Kandidatenregister. Alle drei betreffen Vorgänge vor bzw. am Stichtag; ihr manueller Erstbeobachtungszeitpunkt liegt später. Sie dürfen in die aktuelle Beurteilung eingehen. Bei CRO endet die Abstimmung erst am 17. Dezember. Aus dieser gezielten Stichprobe lässt sich keine allgemeine Fehlerrate ableiten. [Cronos](https://cronos.com/about-cro/) |

## Bewertung nach dem unveränderten Raster

| Dimension | Gewicht | Urteil | Begründung |
|---|---:|---:|---|
| Recherchebreite | 20 % | 9,3 | Alle 100 Identitäten einzeln geprüft, sechs Quellenfamilien versucht, Datentiefe je Familie unterschiedlich. |
| Originalquellenqualität | 20 % | 7,2 | Originale von Behörden, Projekten, Handelsplätzen und unabhängiger Chain-Index; oft nur eine Herkunft für Details. |
| Faktische Tiefe | 25 % | 5,1 | Konkrete Mengen, Verfahren und Vertragsidentitäten verbessert. Nur 23,34 % des gesamten Korpus substanziell; 24 formale Dokumentprüfungen, eine eng bestätigte Kandidatenbeobachtung. |
| Aktualität und PIT | 15 % | 8,6 | Keine Rückdatierung, kontrollierter Replay, weiter nur 30 exakt datierte Coins in sieben Tagen. |
| Neuheit und Redundanz | 10 % | 6,1 | Neue Primärdokumente, aufgelöster Vertragswiderspruch, datierte Fehlzuordnung und neue Gegenbelege. Keine neue Quelle für bloße Syndizierung gezählt. |
| Messbarkeit und Robustheit | 10 % | 9,0 | Gleicher Indexhash, unveränderte Kandidaten und Originalfunktionen, Trennung von Quellen-, Beobachtungs- und Reviewzeit. Selektive Stichproben und nicht erreichbare Receipts bleiben Grenzen. |

Gewichtete Fachbeurteilung **7,375 → 7,4/10**. Bei fixem angereichertem Nenner fehlen 5.136 substanzielle Zeilen bis 70 %. Das ursprüngliche Gate verlangt für 90 % mindestens 30 von 33 und steht bei null. Die unabhängige Bestätigung der Existenz eines Antrags ist separat ausgewiesen. Der Validator hat keinen Eintrag dieses neuen Batches verworfen. Sieben bereits zuvor nicht PIT-fähige Kandidatenprüfungen und 24 historische Suchbeobachtungen außerhalb des aktuellen Snapshotfensters bleiben ausgeschlossen.

[Originales Raster](../../../RESEARCH_QUALITY_SCORECARD.md) · [Maschinenlesbarer Replay und Validierung](20261208_full_universe_metrics.json)

## Abendliche Vertiefung am 8. Dezember 2026

Die Fortsetzung verwendete denselben eingefrorenen Export mit SHA-256 `80d1d6270f2b8200fa24f084068301ed9c4c07417487580629fd6e4c679269df`, dieselben 6.993 kanonischen Produktionszeilen, dieselben 100 CMC-IDs und den PIT-Replaystichtag 18:27:24 UTC. 27 neue Finding-Zeilen wurden nach Produktionsstichtag 17:13:11 UTC beobachtet. Daher sind **0/27** beim Produktionsstichtag zulässig. Keine frühere Zeile wurde verändert.

| Kennzahl | Vorher, identischer Review-Stichtag | Nachher | Veränderung |
|---|---:|---:|---:|
| Kanonische Zeilen | 6.994 | 7.021 | +27 |
| Substanzielle Zeilen | 2.804 | 2.831 | +27 |
| Substanzanteil | 40,0915 % | 40,3219 % | +0,2304 Prozentpunkte |
| Coins mit substanziellem Kontext | 100 | 100 | 0 |
| Coins mit exakt datiertem Kontext in 24 h / 72 h / 7 Tagen | 17 / 27 / 32 | 18 / 28 / 36 | +1 / +1 / +4 |
| Bestehende flache Zeilen, die substanziell wurden | — | **0 von 6.994** | 0 |
| Kandidatenzeilen mit unabhängiger Reviewer-Prüfung | 1 | 20 | +19 |
| Vom retrospektiven Gate erkannte Vorgänge | 3 | 8 | +5 |
| Neue Validator-Verwerfungen | — | **0** | — |

Die 20 externen Prüfungen umfassen Kategorien, daher entsprechen sie nicht 20 eindeutigen Vorgängen. Beide PancakeSwap-Kandidatenzeilen betreffen denselben Snapshot-Vorschlag. Das Produktionsgate bleibt am Quellenstichtag unverändert. Im Replay am späteren Review-Stichtag steigt die Zahl der anerkannten Vorgänge von drei auf acht. Bestätigt wurden eng gefasste Vorschlags-, Abstimmungs- und Ausführungsbeobachtungen, nicht Folgewirkungen in allen Netzwerken oder Marktpreise.

Die Chain-Abgleiche bestätigen für BNB die im Foundation-Post genannte Transaktion, einen erfolgreichen BSC-Receipt und 1.646.196,441 nativ übertragene BNB an eine Dead-Adresse. Das Ethereum-Transferlog der ausgewiesenen 1.987.321,243152 GT nennt dagegen einen normalen Empfänger, dessen dauerhafte Unzugänglichkeit ungeklärt bleibt. Im UNI-Vorgang 97 weisen acht Transferlogs netto 12.500.001,188970410000000001 UNI an den Governance-Timelock aus, nachdem zwei Zwischenbewegungen ausgeschlossen wurden. Für die UNI-Vorgänge 96 und 98–101 wurden Portalhash und Governor-Ausführungslog im selben Block abgeglichen. Die einzelnen Receipt-Abfragen waren nicht verfügbar. Damit ist jeweils der protokollierte Governance-Schritt belegt, nicht eine Wirkung auf Gebühren, andere Chains oder Preise.

Die Cronos-REST-Abfrage zeigt Proposal 38 am 3. Dezember eingereicht und am beobachteten Block 33.230.984 in der Abstimmungsphase. Der am 8. Dezember aktualisierte offene ADR-008-Entwurf weist auf rund 4,5 Milliarden CRO Differenz zwischen 45,5 Milliarden gesperrtem Reservebestand und 50 Milliarden geplanter Vernichtung hin. Vorgesehen ist eine Vorfinanzierung. Abstimmung, Finanzierung und spätere Burns sind getrennte Schritte. Weitere Prüfungen konkretisieren den Aave/Sentora-Entwurf mit einer offenen Frage zur PRIME-Liquidierbarkeit, den Sky-Spell, Pyths ausgewiesene ARR und die Aptos-Stablecoinreihe. Diese Betriebs-, Governance- und Bestandsangaben belegen keine Token-Cashflows.

68 von 93 protokollierten Suchergebnissen waren Indexspuren. 24 Quellenkörper wurden gelesen, verteilt über 16 Assets. Die 72 Assets mit einem zielgerichteten Suchprotokoll durchliefen nicht jeweils alle sechs Quellenfamilien. Die Recherche ergänzt die frühere Abdeckung. Sie ist keine neue vollständige Universumsprüfung.

### Bewertung nach dem unveränderten Raster

| Dimension | Gewicht | Vorher | Jetzt | Begründung |
|---|---:|---:|---:|---|
| Recherchebreite | 20 % | 9,3 | 9,3 | Frühere Bewertung beibehalten. In der Abendrunde gab es keine neue vollständige Sechs-Familien-Prüfung pro Asset. |
| Originalquellenqualität | 20 % | 7,2 | 7,8 | Externe Vergleiche und Primär-/Chain-Dokumente stützen 20 Kandidatenzeilen. Ein Teil der Bestätigung deckt nur Ankündigung oder Ballot ab. |
| Faktische Tiefe | 25 % | 5,1 | 5,4 | Mengen, Adressen, Parameter und Gegenbelege sind konkreter. Der volle Nenner bleibt bei 40,32 % substantiellen Texten. Keine bestehende flache Zeile wurde substanziell. |
| Aktualität und PIT | 15 % | 8,6 | 8,7 | Exakt datierter 7-Tage-Kontext steigt im gleichen Review-Replay von 32 auf 36 Coins. Bei Produktionsstichtag sind 0 neue Quellen zulässig. |
| Neuheit und Redundanz | 10 % | 6,1 | 6,6 | Neue Abstimmungs- und Transaktionsabgleiche, Aptos-Zeitreihe und Paxos-Reservenabgleich. Historische Meldungen erhöhen den Aktualitätszähler nicht. |
| Messbarkeit und Robustheit | 10 % | 9,0 | 9,1 | Gleicher Exporthash und PIT-Replay, keine neue Validator-Verwerfung. Auswahl und inhaltliche Reviewerurteile sind keine unabhängige Audit-Stichprobe. |

Der gewichtete Fachscore aus den in der Tabelle ausgewiesenen Dimensionen ist **7,645/10**; auf eine Dezimalstelle gerundet **7,6/10**. Die ursprünglich angegebene Zahl 7,72/10 ist mit diesen Tabellenwerten nicht reproduzierbar und wird im Scorecard-Nachtrag vom 9. Dezember rechnerisch korrigiert. Er bleibt eine qualitative Beurteilung anhand des unveränderten Rasters. 9,0 ist nicht erreicht. Das 70%-Korpusziel und die Kandidatenschwelle sind nicht erfüllt. Die zusätzlichen Zeilen erhöhen den Anteil substantieller Texte, adressieren aber keine einzige flache Bestandszeile. Die gezielten Prüfungen sind selektiv und lassen wesentliche Lücken bei aktuellen Ereignisbelegen offen. Der Status bleibt **PARTIAL_RESEARCH**. Eine Handelsprognose wurde nicht erstellt.

[Abendlicher Replay- und Gate-Vergleich](20261208_evening_deepening_metrics.json) · [Reviewerbatch](semantic_reviews/20261208_evening_deepening.json) · [Archivierte Chain-Antworten](20261208_evening_deepening_chain.json)


## Nachtrag am 9. Dezember: manuelle Claim-Reviews und Workflow-Abgleich

Die letzten beiden Läufe sind [Run 48382922319](https://github.com/SnakU4/crypto-market-data/actions/runs/48382922319) und [Run 48386181324](https://github.com/SnakU4/crypto-market-data/actions/runs/48386181324). Der manuell gestartete Lauf 19 war mit allen sechs Jobs erfolgreich; sein V8-Artefakt enthält 100 Coin-Karten und hash-verifizierte Archive, meldet aber weiterhin partielle Claim-Verifizierung und `verified_9_out_of_10=false`. Der spätere Lauf 21 war insgesamt erfolgreich, führte jedoch nur den Open-Intelligence-Job aus; fünf andere Jobs wurden übersprungen. Dessen Artefakt dokumentiert 14.710 Evidenzindex-Einträge und 9/9 bestandene Offline-Tests.

Seit dem Abendbericht liegen zehn neue append-only Finding-Einträge in `findings.jsonl` und elf Claim-Review-Zeilen in den Review-Dateien vor. Die zwei CAKE-Zeilen betreffen einen Vorschlag. Die Reviews vertiefen unter anderem den laufenden PENDLE-Buyback-Mechanismus und dessen nicht abgeglichene 4,0x-Aussage, einen INJ-Burn im Verhältnis zur geschätzten Emission, den ARB-Abstimmungsausgang ohne behauptete Auslieferung, die teilweise CAKE-Umsetzung sowie zwei Lido-Vorschläge ohne Beschlusswirkung. Diese Nachweise belegen keine Preiswirkung oder pauschale Netto-Deflation.

Der aktuelle Default-Branch-Gate-Stand bleibt davon getrennt: 4 von 48 Kandidatenansprüchen sind als unabhängige exakte Vorkommnisse anerkannt; 17 Ansprüche haben eine sekundäre Quellenprüfung. 48 Kandidaten bleiben laut Gate excerpt-basiert und nicht qualitätsverifiziert. Die neuen manuellen Reviews sind inhaltlich nützlich, erfüllen aber nicht durchgängig die maschinenprüfbaren Quellen-Hash- und Gate-Zuordnungsfelder. Deshalb wird der Gate-Zähler nicht aus den Review-Bezeichnungen hochgerechnet.

Das aktualisierte Scorecard-Urteil beträgt **7,8/10**, weiterhin `PARTIAL_RESEARCH`. Der neue Stand hebt nur Faktentiefe und Neuheit moderat an; der 70%-Korpustest und das 90%-Kandidaten-Gate sind nicht erreicht. Die vollständige Neubewertung und die getrennten Zähler stehen in [RESEARCH_QUALITY_SCORECARD.md](../../../RESEARCH_QUALITY_SCORECARD.md).


### Retrospective source-capture follow-up after the workflow cutoff

A new hash-backed review was added at [20261209T194810Z_arbitrum_proposal_source_capture.json](semantic_reviews/20261209T194810Z_arbitrum_proposal_source_capture.json). It confirms the specific Binance-authored proposal occurrence across the Foundation forum, a Tally-linked on-chain proposal/vote record and independent BlockPinned reporting. Hashes identify the exact extracted page-text captures. The forum, Snapshot and on-chain publication dates are kept distinct; vote passage and queueing are not treated as final delivery. The review time (19:48:10Z) is later than the run's gate cutoff, so the latest 4/48 count remains unchanged. It can only be evaluated at a later cutoff; no workflow was started.
