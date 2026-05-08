import numpy as np
import pandas as pd
from collections import Counter
from itertools import combinations
import random

def strategia_caldi(df: pd.DataFrame, 
                    n_schedine: int = 200,
                    n_candidati: int = 5000) -> list[tuple]:
    """
    Genera n_schedine usando campionamento pesato sulle frequenze storiche.
    I numeri più 'caldi' (usciti più spesso) hanno più probabilità di essere scelti.
    
    Parametri:
        df          : DataFrame con colonne n1..n6
        n_schedine  : quante schedine finali vogliamo
        n_candidati : quante schedine generare prima della selezione greedy
    
    Ritorna:
        lista di tuple (n1, n2, n3, n4, n5, n6) ordinate
    """

    # ── Step 1: frequenze ──────────────────────────────────────────
    # Appiattisco tutti i numeri estratti in un unico array
    tutti = df[["n1","n2","n3","n4","n5","n6"]].values.flatten()
    conteggi = Counter(tutti)

    # Costruisco il vettore delle frequenze per i numeri 1-90
    # Smoothing di Laplace: aggiungo 1 a ogni conteggio
    # (così un numero mai uscito non ha peso 0, solo peso molto basso)
    freq = np.array([conteggi.get(n, 0) + 1 for n in range(1, 91)], dtype=float)
    pesi = freq / freq.sum()  # normalizzo → somma = 1

    numeri = np.arange(1, 91)

    print("Top 10 numeri più caldi:")
    top10 = sorted(range(1, 91), key=lambda n: pesi[n-1], reverse=True)[:10]
    for n in top10:
        print(f"  {n:2d} → uscito {conteggi.get(n,0):3d} volte  (peso {pesi[n-1]:.4f})")

    # ── Step 2: Monte Carlo pesato ─────────────────────────────────
    # Genero n_candidati schedine uniche campionando senza ripetizione
    # con probabilità proporzionale ai pesi
    print(f"\nGenero {n_candidati:,} schedine candidate...")
    candidati = set()
    tentativi = 0
    max_tentativi = n_candidati * 5

    while len(candidati) < n_candidati and tentativi < max_tentativi:
        tentativi += 1
        scelta = np.random.choice(numeri, size=6, replace=False, p=pesi)
        candidati.add(tuple(sorted(scelta)))

    candidati = list(candidati)
    print(f"  Generate {len(candidati):,} schedine uniche")

    # ── Step 3: greedy coverage ────────────────────────────────────
    # Obiettivo: scegliere le 200 schedine che coprono il massimo
    # numero di ambi (coppie) distinti → schedine più "diverse" tra loro
    # 
    # Ogni schedina da 6 numeri contiene C(6,2) = 15 ambi possibili
    # Due schedine simili condividono molti ambi → spreco di budget
    # 
    # Algoritmo greedy: ad ogni step scelgo la schedina che aggiunge
    # più ambi nuovi rispetto a quelli già coperti
    print(f"\nSelezione greedy coverage ({n_schedine} schedine)...")

    candidati_sets = [set(combinations(s, 2)) for s in candidati]
    selezionate = []
    ambi_coperti = set()

    # Prima schedina: casuale (tutte ne hanno 15, pari merito)
    idx = random.randint(0, len(candidati) - 1)
    selezionate.append(candidati[idx])
    ambi_coperti |= candidati_sets[idx]
    candidati.pop(idx)
    candidati_sets.pop(idx)

    while len(selezionate) < n_schedine and candidati:
        # Calcola quanti ambi nuovi aggiunge ogni candidata
        nuovi = [len(cs - ambi_coperti) for cs in candidati_sets]
        max_nuovi = max(nuovi)

        # In caso di parità scelgo a caso tra le migliori
        migliori = [i for i, v in enumerate(nuovi) if v == max_nuovi]
        idx = random.choice(migliori)

        selezionate.append(candidati[idx])
        ambi_coperti |= candidati_sets[idx]
        candidati.pop(idx)
        candidati_sets.pop(idx)

    # ── Step 4: statistiche finali ─────────────────────────────────
    ambi_totali = 90 * 89 // 2  # = 4005
    print(f"\n✅ Schedine selezionate: {len(selezionate)}")
    print(f"   Ambi unici coperti:   {len(ambi_coperti):,} / {ambi_totali:,} possibili")
    print(f"   Copertura:            {len(ambi_coperti)/ambi_totali*100:.1f}%")

    return selezionate