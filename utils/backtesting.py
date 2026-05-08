import pandas as pd

def backtesting(schedine: list[tuple], df_test: pd.DataFrame) -> pd.DataFrame:
    """
    Per ogni estrazione del df_test mostra il miglior risultato
    ottenuto tra tutte le schedine giocate.
    """

    premi = {
        2: 5,
        3: 25,
        4: 300,
        5: 20_000,
        "5+1": 500_000,
        6: 50_000_000,
    }

    risultati = []

    for _, row in df_test.iterrows():
        estratti = set(row[["n1","n2","n3","n4","n5","n6"]].astype(int))
        jolly = int(row["jolly"]) if pd.notna(row.get("jolly")) else None

        miglior_match = 0
        miglior_categoria = None
        n_vincenti = 0  # quante schedine hanno vinto qualcosa

        conteggi = {2: 0, 3: 0, 4: 0, 5: 0, "5+1": 0, 6: 0}

        for schedina in schedine:
            match = len(set(schedina) & estratti)
            jolly_match = jolly in schedina if jolly else False

            if match == 6:
                cat = 6
            elif match == 5 and jolly_match:
                cat = "5+1"
            elif match == 5:
                cat = 5
            elif match == 4:
                cat = 4
            elif match == 3:
                cat = 3
            elif match == 2:
                cat = 2
            else:
                continue

            conteggi[cat] += 1
            n_vincenti += 1

            # tiene traccia del miglior risultato
            match_val = 5.5 if cat == "5+1" else cat  # 5+1 vale più di 5
            if match_val > miglior_match:
                miglior_match = match_val
                miglior_categoria = cat

        vinto = sum(conteggi[c] * premi[c] for c in conteggi)

        risultati.append({
            "data":             row.get("date", ""),
            "estratti":         sorted(estratti),
            "miglior_risultato": miglior_categoria if miglior_categoria else "—",
            "schedine_vincenti": n_vincenti,
            "pt2":  conteggi[2],
            "pt3":  conteggi[3],
            "pt4":  conteggi[4],
            "pt5":  conteggi[5],
            "pt5+1": conteggi["5+1"],
            "pt6":  conteggi[6],
            "vinto_€": vinto,
            "speso_€": len(schedine) * 1.0,
            "bilancio_€": vinto - len(schedine) * 1.0,
        })

    df_out = pd.DataFrame(risultati)

    # ── Stampa riga per riga ───────────────────────────────────────
    print("=" * 75)
    print(f"  {'DATA':<14} {'ESTRATTI':<25} {'BEST':<6} {'PT2':>4} {'PT3':>4} {'PT4':>4} {'VINTO':>10}")
    print("=" * 75)
    for _, r in df_out.iterrows():
        estratti_str = str(r["estratti"])
        print(
            f"  {r['data']:<14} "
            f"{estratti_str:<25} "
            f"{str(r['miglior_risultato']):<6} "
            f"{r['pt2']:>4} "
            f"{r['pt3']:>4} "
            f"{r['pt4']:>4} "
            f"{r['vinto_€']:>10,.0f}€"
        )

    # ── Riepilogo finale ───────────────────────────────────────────
    print("=" * 75)
    print(f"  Totale speso : €{df_out['speso_€'].sum():>10,.0f}")
    print(f"  Totale vinto : €{df_out['vinto_€'].sum():>10,.0f}")
    print(f"  Bilancio     : €{df_out['bilancio_€'].sum():>+10,.0f}")
    print("=" * 75)

    return df_out