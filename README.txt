
1. DESCRIZIONE DEL PROGETTO
---------------------------------------------------------------------------
Il progetto risolve un problema di allocazione risorse (turisti in hotel)
nella città di Roma, gestendo vincoli di budget, capacità delle strutture
e resistenza fisica (distanza massima percorribile).

Il sistema è stato modellato interamente in Answer Set Programming (ASP)
e include uno script Python di supporto per l'esecuzione automatizzata
di esperimenti su istanze multiple, come richiesto dalle specifiche.

2. STRUTTURA DEI FILE
---------------------------------------------------------------------------
La cartella consegnata contiene i seguenti file:

* project.lp          -> Il codice sorgente ASP (Core Logic). Contiene:
                         - Modellazione del dominio (Hotel, POI, Distanze).
                         - Regole di generazione e vincoli (Hard Constraints).
                         - Logica di ottimizzazione (doppio obiettivo).

* esperimenti.py      -> Script Python per l'automazione dei test.
                         Genera istanze randomiche, esegue Clingo in batch
                         e produce grafici comparativi.
                         Nota: Utilizza un SEED fisso per garantire la
                         riproducibilità dei risultati.

* Relazione.pdf       -> Documento dettagliato con analisi del modello,
                         scelte progettuali e risultati sperimentali.

* istanza_demo.lp     -> Un file di input di esempio (3 persone) per testare
                         il codice manualmente senza usare Python.

* README.txt          -> Questo file.

3. REQUISITI SOFTWARE
---------------------------------------------------------------------------
Per eseguire il progetto sono necessari:
- Clingo (eseguibile da terminale).
- Python 3.x (solo per lo script degli esperimenti).
- Librerie Python richieste: `clingo`, `matplotlib`.

4. ISTRUZIONI PER L'ESECUZIONE
---------------------------------------------------------------------------

MODALITÀ A: Esecuzione Manuale (Solo ASP)
-----------------------------------------
Per testare la logica su una singola istanza (utilizzando il file di
esempio fornito 'istanza_demo.lp'), aprire il terminale nella cartella
del progetto.

Il programma accetta una costante 'mode' per decidere l'obiettivo:

1. Per minimizzare i KM percorsi (massimo comfort):
   $ clingo project.lp istanza_demo.lp -c mode=1 --opt-mode=optN

2. Per minimizzare i COSTI totali (massimo risparmio):
   $ clingo project.lp istanza_demo.lp -c mode=2 --opt-mode=optN

Nota: L'output mostrerà l'assegnazione ottima ('alloggia/2') e i 
riepiloghi statistici (costi totali e km totali).

MODALITÀ B: Esecuzione Esperimenti (Python + ASP)
-------------------------------------------------
Per riprodurre gli esperimenti citati nella relazione e generare i grafici
automaticamente:

1. Installare le dipendenze Python (se non presenti):
   $ pip install clingo matplotlib

2. Eseguire lo script:
   $ python esperimenti.py

3. Cosa farà lo script:
   - Genererà 5 istanze casuali con 20 persone ciascuna.
   - Utilizzerà il SEED=42 per garantire che i dati siano identici
     a quelli riportati nella Relazione.
   - Risolverà ogni istanza in entrambe le modalità (mode=1 e mode=2).
   - Stamperà a video il dettaglio delle assegnazioni (chi va dove).
   - Salverà il grafico dei risultati come 'grafico_report.png'.

===========================================================================