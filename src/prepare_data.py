from pathlib import Path

import pandas as pd


def main():
    project_dir = Path(__file__).resolve().parents[1]

    source = (
        project_dir
        / "data/raw/credit_card_transactions-ibm_v2.csv"
    )
    destination = (
        project_dir
        / "data/processed/transactions_2017-11_2019-10.csv"
    )
    temporary = destination.with_suffix(".csv.tmp")

    destination.parent.mkdir(parents=True, exist_ok=True)

    start = pd.Timestamp("2017-11-01")
    end = pd.Timestamp("2019-11-01")

    row_count = 0
    fraud_count = 0
    write_header = True

    reader = pd.read_csv(
        source,
        dtype="string",
        keep_default_na=False,
        chunksize=250_000,
    )

    with temporary.open("w", encoding="utf-8", newline="") as output:
        for chunk in reader:
            dates = pd.to_datetime({
                "year": chunk["Year"],
                "month": chunk["Month"],
                "day": chunk["Day"],
            })

            selected = chunk.loc[(dates >= start) & (dates < end)]

            selected.to_csv(output, index=False, header=write_header)
            write_header = False

            row_count += len(selected)
            fraud_count += selected["Is Fraud?"].eq("Yes").sum()

    if row_count == 0:
        raise ValueError("В выбранном периоде не найдено операций.")

    temporary.replace(destination)

    print("Сохранено операций:", row_count)
    print("Мошеннических операций:", fraud_count)
    print("Файл:", destination)


if __name__ == "__main__":
    main()