import clingo
import random
import matplotlib.pyplot as plt
import os


try:
    from google.colab import drive

    drive.mount('/content/drive')
    PATH_DRIVE = '/content/drive/MyDrive/asp/'
except ImportError:
    PATH_DRIVE = '.'

FILE_ASP = os.path.join(PATH_DRIVE, 'project.lp')

if not os.path.exists(FILE_ASP):
    FILE_ASP = 'project.lp'
    if not os.path.exists(FILE_ASP):
        raise FileNotFoundError(f"ERRORE: Non trovo project.lp né in {PATH_DRIVE} né nella cartella corrente.")

# --- CONFIGURAZIONE E RIPRODUCIBILITÀ ---
NUM_ESPERIMENTI = 5
NUM_PERSONE = 20
GIORNI_EVENTO = 7
SEED = 42

random.seed(SEED)


# --- GENERATORE ---
def genera_persone_random(n):
    asp_facts = ""
    for i in range(1, n + 1):
        budget = random.randint(400, 1500)
        max_km = random.randint(10, 50)
        start = random.randint(1, GIORNI_EVENTO - 2)
        dur = random.randint(1, 3)
        asp_facts += f"persona(p{i}, {budget}, {max_km}, {start}, {dur}).\n"
    return asp_facts


# --- SOLVER ---
def risolvi_con_clingo(dati_persone, mode):
    with open(FILE_ASP, "r") as f:
        programma_base = f.read()

    ctl = clingo.Control(["--opt-mode=optN", f"-c mode={mode}"])
    ctl.add("base", [], programma_base + dati_persone)
    ctl.ground([("base", [])])

    risultati = {"costo": 0, "km": 0, "status": "UNSAT", "assegnazioni": []}

    def on_model(model):
        risultati["status"] = "SAT"
        current_assignments = []
        for symbol in model.symbols(shown=True):
            if symbol.name == "stat_costo_totale":
                risultati["costo"] = symbol.arguments[0].number
            if symbol.name == "stat_km_totali":
                risultati["km"] = symbol.arguments[0].number
            if symbol.name == "alloggia":
                persona = symbol.arguments[0].name
                hotel = symbol.arguments[1].name
                current_assignments.append((persona, hotel))

        current_assignments.sort()
        risultati["assegnazioni"] = current_assignments

    ctl.solve(on_model=on_model)
    return risultati


# --- MAIN LOOP ---
dati_grafico = []
print(f"\n--- AVVIO TEST RIPRODUCIBILI (SEED: {SEED}) ---\n")

for i in range(NUM_ESPERIMENTI):
    persone = genera_persone_random(NUM_PERSONE)

    res_km = risolvi_con_clingo(persone, 1)  # Min Km
    res_costi = risolvi_con_clingo(persone, 2)  # Min Costi

    if res_km["status"] == "SAT" and res_costi["status"] == "SAT":
        diff = res_km['costo'] - res_costi['costo']
        print(f"Exp {i + 1}: Successo. (Risparmio possibile: {diff}€)")

        if i == 0:
            print("\n" + "=" * 60)
            print(f" DETTAGLIO ASSEGNAZIONI (ESPERIMENTO {i + 1})")
            print("=" * 60)
            print(f"{'PERSONA':<10} | {'MODE 1 (Comfort)':<20} | {'MODE 2 (Risparmio)':<20}")
            print("-" * 60)

            map_km = dict(res_km["assegnazioni"])
            map_costi = dict(res_costi["assegnazioni"])
            sorted_keys = sorted(map_km.keys(), key=lambda x: int(x[1:]))

            for p in sorted_keys:
                h_km = map_km.get(p, "N/A")
                h_costi = map_costi.get(p, "N/A")
                diff_flag = " <--" if h_km != h_costi else ""
                print(f"{p:<10} | {h_km:<20} | {h_costi:<20}{diff_flag}")

            print("-" * 60)
            print(f"{'TOTALE €':<10} | {res_km['costo']:<20} | {res_costi['costo']:<20}")
            print(f"{'TOTALE KM':<10} | {res_km['km']:<20} | {res_costi['km']:<20}")
            print("=" * 60 + "\n")

        dati_grafico.append({
            "exp": i + 1,
            "costo_ottimizzato": res_costi["costo"],
            "costo_non_ottimizzato": res_km["costo"]
        })
    else:
        print(f"Exp {i + 1}: UNSAT (Saltato)")

# --- PLOT ---
if dati_grafico:
    x = [d["exp"] for d in dati_grafico]
    y_min = [d["costo_ottimizzato"] for d in dati_grafico]
    y_max = [d["costo_non_ottimizzato"] for d in dati_grafico]

    plt.figure(figsize=(10, 6))
    plt.bar([i - 0.2 for i in x], y_min, width=0.4, label='Min Costi (Mode 2)', color='green')
    plt.bar([i + 0.2 for i in x], y_max, width=0.4, label='Min Km (Mode 1)', color='#ff6666')
    plt.xlabel('Esperimento')
    plt.ylabel('Costo Totale (€)')
    plt.title(f'Confronto Costi Totali (Seed: {SEED})')
    plt.legend()
    plt.grid(axis='y', linestyle='--', alpha=0.5)

    # Salva il grafico
    plt.savefig("grafico_report.png")
    print("Grafico salvato come 'grafico_report.png'")
    # plt.show() 