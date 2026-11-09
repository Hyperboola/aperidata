<p align="center"><img src="docs/logo.png" width="120" alt="aperidata"></p>

# aperidata

**Un dato ISTAT al giorno, trasformato in un carosello Instagram, in un set di slide verticali e in un video animato. Senza inventare niente.**

*A pipeline that turns one official Italian statistic per day into an Instagram carousel, vertical slides and an animated MP4 — every number computed from the data, no AI in the loop.*

![Un post: copertina, grafico, chiusura](docs/esempio-serie.jpg)

<sub>Tre slide di un post generato dal codice, dai dati ISTAT dell'inflazione. [Il video che ne esce](docs/esempio-video.mp4) · [un confronto tra aree](docs/esempio-confronto.jpg)</sub>

## Cosa fa

Ogni giorno della settimana ha un tema (soldi, lavoro, popolazione, casa, vita quotidiana). Da `calendario.toml` il programma:

1. **trova i dataset** del catalogo ISTAT per il tema del giorno e prende il più recente non ancora usato;
2. **sceglie la serie** giusta dentro il dataset (il totale, l'indicatore, il territorio completo) con regole esplicite;
3. **scarica i dati** dall'API SDMX di ISTAT, rispettando i suoi limiti, e li controlla;
4. **calcola tutti i numeri** di una possibile storia (ultimo dato, variazioni, picchi, medie) e compone copertina, grafico e chiusura;
5. **disegna** le slide in HTML/CSS con Chromium: JPEG 4:5 per il feed, 9:16 per reel e stories, e un **video MP4** in cui il grafico si costruisce periodo dopo periodo;
6. apre una **redazione** nel browser, in locale, dove rivedi i testi, cambi il grafico o la serie e approvi il post.

## I grafici

Ogni post sceglie il grafico più adatto ai suoi dati, e il programma li fa **alternare** perché la pagina non sembri sempre la stessa.

![Mappa dell'Italia, prima e dopo, ciambella](docs/esempio-grafici.jpg)

| Storia | Grafici | Quando |
| --- | --- | --- |
| **Serie nel tempo** | colonne, linea, area | un fenomeno su più anni o mesi |
| **Confronto tra aree** | **mappa dell'Italia**, **prima e dopo**, barre in classifica, **ciambella** | le regioni o le macro-aree nell'ultimo periodo |

- La **mappa** segue il linguaggio delle barre: la regione evidenziata (di solito la prima) è l'arancione pieno, le altre sfumano in un grigio-blu, più scuro dove il valore è più alto. Serve il nome di tutte e 20: se ne manca una, niente mappa (una cartina con un buco direbbe il falso).
- **Prima e dopo** (da 3 a 8 aree) mostra per ogni area due barre che partono dallo stesso zero, il primo e l'ultimo periodo, con i due numeri e la variazione: si legge da sinistra a destra come ogni barra. Quando è questo il grafico **cambia anche la storia**: la copertina mostra il cambiamento più forte, e i testi dicono se si cresce o si cala ("Il calo più forte: Nord-ovest"), non chi è primo in classifica.
- La **ciambella** compare solo se le parti sommano al totale, e sono al massimo 6.
- Tutti i grafici funzionano su sfondo chiaro e scuro, in tre formati: post 4:5, verticale 9:16 e **video animato**. Nel video, le classifiche lunghe mostrano le 5 prime e le 5 ultime righe, perché le altre non si leggerebbero.

**Provare un grafico dal vivo.** Per vedere subito la mappa o la ciambella, senza aspettare che la rotazione le scelga:

```bash
python -m pipeline.run --settimana --dal AAAA-MM-GG --giorni 1 --prova mappa --sottotema occupazione
python -m pipeline.run --settimana --dal AAAA-MM-GG --giorni 1 --prova ciambella --sottotema stranieri
```

Il programma cerca, nel sottotema indicato, un dataset che permetta quel grafico (la mappa vuole tutte e 20 le regioni, la ciambella parti che sommano al totale) e ne fa un post, anche in un giorno senza tema come il sabato. Se non lo trova, non fa niente.

**I grafici ruotano, come i colori.** Ogni post usa il grafico che segue l'ultimo nel giro, e il calendario decide quale giro:

```toml
rotazione_grafici = ["linea", "mappa", "colonne", "ciambella", "area", "prima_dopo"]   # una lista vuota la spegne
```

Quando tocca alla mappa, il programma cerca, tra i sottotemi del giorno, un dataset con tutte e 20 le regioni; per la ciambella conteggi che sommano al totale, per il prima e dopo da 3 a 8 aree. Se in 12 minuti non ne trova uno adatto, quel giorno sceglie liberamente (così un post esce comunque) e il giorno dopo riprova. Dopo due tentativi falliti di fila passa al grafico successivo. I grafici sono sei e i post cinque a settimana, quindi il giro si sposta di uno ogni settimana: un giorno non ha sempre lo stesso grafico (con cinque grafici e cinque giorni, il lunedì sarebbe sempre la mappa). Nel `storico.json` ogni post ricorda quale grafico era in turno e quale è riuscito. Rifacendo giorni passati, la rotazione (anche quella delle copertine) guarda solo i post precedenti a quella data.

**Provare un grafico dal vivo**, senza aspettare il suo turno:

```bash
python -m pipeline.run --settimana --dal AAAA-MM-GG --giorni 1 --prova mappa --sottotema occupazione
python -m pipeline.run --settimana --dal AAAA-MM-GG --giorni 1 --prova ciambella --sottotema stranieri
```

Cerca, nel sottotema indicato, un dataset che permetta quel grafico e ne fa un post, anche in un giorno senza tema come il sabato. Se non lo trova, non fa niente.

**La varietà è una regola, non un caso.** Quando la rotazione è spenta, dopo una serie il programma cerca un confronto tra territori, e dopo un confronto una serie; nei confronti alterna le regioni (che permettono la mappa) e le macro-aree; e i grafici dei confronti seguono un giro (mappa, ciambella, prima e dopo, barre), saltando quelli non adatti ai dati.

## Perché è fatto così

**Niente AI, di proposito.** Un post sui dati vale quanto è vero. Qui ogni cifra viene calcolata dal codice e i testi sono composti da modelli: non c'è niente che possa "allucinare". La redazione controlla poi che nei testi, anche quelli riscritti a mano, non compaia **nessun numero che non sia nei dati**.

**Controlli sui dati, nati da errori veri.** Ogni regola qui sotto esiste perché un post sbagliato è stato generato davvero, e ognuna ha un test:

| Il rischio | Cosa fa il codice |
| --- | --- |
| Una *parte* spacciata per il *tutto* (es. "regione non indicata" come totale del turismo) | scarta le voci residuali e dichiara nel titolo ogni parte scelta |
| Una classifica per aree a cui manca un'area (il "primo" non lo sarebbe) | accetta solo suddivisioni complete dell'Italia e verifica la coerenza con il dato nazionale |
| Un numero indice ("120", base 2021=100) senza significato per chi legge | racconta la variazione, non il livello |
| Un'inflazione già espressa in % trattata come un indice | riconosce le misure che sono già variazioni |
| Valori negativi su colonne o aree (che partono da zero) | in quel caso ammette solo la linea |
| Serie quasi ferme (la popolazione) raccontate in percentuale ("+0,0%") | racconta la differenza in valore, e lo dichiara |
| Dati vecchi | soglia di freschezza per ogni frequenza |

**Rispetto per l'API.** ISTAT accetta poche richieste al minuto: il client aspetta tra una richiesta e l'altra, mette tutto in cache su disco e ricorda per settimane cosa ha già scoperto di ogni dataset (quali frequenze ha, quanto è recente, quali non si lasciano raccontare).

**Persona nel ciclo.** Il codice prepara, una persona decide. La redazione segnala unità mancanti, codici ISTAT, inglese e numeri estranei ai dati, ma sono suggerimenti: l'ultima parola è di chi approva. Un post approvato sparisce dalla redazione.

## Come è organizzato

```
calendario.toml ─► categorie ISTAT ─► dataset candidati
                                           │  pipeline/scegli.py     regole di scelta
                                           ▼
                        serie (codici) ─► download + controlli         pipeline/run.py
                                           │  pipeline/racconta.py   menù di numeri → storia
                                           ▼
                        slide (HTML/CSS) ─► Chromium ─► JPEG 4:5 e 9:16  ·  video MP4 (ffmpeg)
                                           │  pipeline/disegna.py
                                           ▼
                        redazione nel browser: rivedi · rigenera · approva   pipeline/redazione.py
```

| File | Cosa fa |
| --- | --- |
| `pipeline/run.py` | la giornata: rotazione dei temi e delle frequenze, storico, cartelle di output |
| `pipeline/scegli.py` | dal dataset alla serie: codici, soggetto, unità, controlli |
| `pipeline/racconta.py` | dai numeri alla storia: menù di numeri e testi a modello |
| `pipeline/disegna.py` | slide con Playwright, video fotogramma per fotogramma + ffmpeg |
| `pipeline/redazione.py` | la redazione locale (server HTTP standard library, nessun framework) |
| `pipeline/ricognizione.py` | facoltativo: legge in anticipo tutto il catalogo per rendere veloci i lanci successivi |
| `sources/istat.py`, `rete.py` | client SDMX con pause, tentativi e cache |
| `templates/` | le slide e il video, in HTML/CSS (Jinja2) |

## Installazione e uso

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium

python -m pipeline.run --settimana     # prepara la prossima settimana (la prima volta ci vuole tempo)
python -m pipeline.redazione           # rivedi i post su http://localhost:8765
```

I font (Bricolage Grotesque, Instrument Sans, IBM Plex Mono, tutti open source) si scaricano da soli al primo avvio.
Comandi utili: `--settimane 2`, `--dal 2026-10-12`, `--rifai`; `python -m pipeline.storico` per vedere cosa è già uscito.

Il risultato sta in `output/AAAA/MM/GG/`:

```
post/    slide del carosello (1080×1350)
reel/    le stesse slide in verticale (1080×1920)
video/   il grafico animato (MP4, 12 secondi)
altri/   rapporto, dati usati, didascalia e riepilogo.md
```

## Un bug interessante

Un video uscì fermo dopo un "Salva e rigenera". Il file aveva **due blocchi `moov`** e migliaia di errori di decodifica: due richieste ravvicinate alla redazione (un minuto di attesa senza segnali invita a ricliccare) scrivevano lo stesso file insieme. La correzione ha tre parti: il video si scrive in un file provvisorio e si sostituisce in modo atomico, la redazione esegue una rigenerazione alla volta, e il pulsante si disabilita. `test_due_rigenerazioni_insieme_non_rovinano_il_video` riproduce il guasto con due processi.

## Limiti noti

- L'API di ISTAT a volte non risponde; la pipeline si ferma con garbo e riprende dalla memoria, ma la prima esplorazione è lenta.
- I testi sono a modello: vanno rifiniti in redazione, ed è una scelta (si veda sopra), non una mancanza.
- Non pubblica su Instagram: la pubblicazione resta manuale.
- Testi e nomi dei campi sono in italiano.

## Dati, licenze e marchio

- **Codice**: licenza MIT (vedi `LICENSE`).
- **Dati**: ISTAT, licenza [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). La fonte e la licenza sono scritte in ogni slide e in ogni didascalia.
- **Font**: SIL Open Font License.
- **Confini delle regioni** (la mappa): ISTAT, CC BY 4.0, ridistribuiti da [openpolis/geojson-italy](https://github.com/openpolis/geojson-italy) e semplificati con `scripts/prepara_mappa.py`.
- **Nome e logo "aperidata"**: non sono coperti dalla licenza del codice.
