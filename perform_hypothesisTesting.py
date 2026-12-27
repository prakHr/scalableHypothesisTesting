
import pandas as pd
import multiprocessing
import warnings

from pprint import pprint
from mpire import WorkerPool
from dython.nominal import associations


# Suppress only Dython's floating-point rounding warning
warnings.filterwarnings(
    "ignore",
    message=r"Rounded V = .* to 1\.0.*",
    category=RuntimeWarning,
    module=r"dython\.nominal"
)


def get_hypothesis_test_from_csv_file(df, name, list_of_columns):

    result = []

    for name2 in list_of_columns:

        try:

            # Handle comparison of a column with itself
            if name == name2:

                var = {
                    "significant": False,
                    "score": 1.0,
                    "method": "Self association"
                }

            else:

                pair_df = df[[name, name2]].copy()

                association_result = associations(
                    pair_df,
                    nominal_columns="all",
                    compute_only=True,
                    plot=False,
                    cramers_v_bias_correction=False
                )

                score = association_result["corr"].iloc[0, 1]

                # Handle floating-point precision
                score = max(0.0, min(1.0, float(score)))

                var = {
                    "significant": abs(score) > 0.5,
                    "score": score,
                    "method": "Theil's U / Cramer's V"
                }

            result.append(var)

        except Exception as e:

            result.append({
                "significant": None,
                "score": None,
                "method": "Failed",
                "error": str(e)
            })

    return {
        "name": name,
        "list_of_columns": list_of_columns,
        "result": result
    }


def get_hypothesis_tests_from_csv_file(
    csv_file_path,
    progress_bar=True
):

    df = pd.read_csv(csv_file_path)

    list_of_columns = list(df.columns)

    results = []

    for name in list_of_columns:

        my_dict = {
            "df": df,
            "name": name,
            "list_of_columns": list_of_columns
        }

        results.append(my_dict)

    num_cores = max(multiprocessing.cpu_count() // 2, 1)

    # Limit workers to avoid excessive memory consumption
    num_cores = min(num_cores, 4)

    with WorkerPool(
        n_jobs=num_cores,
        daemon=False
    ) as pool:

        results = pool.map(
            get_hypothesis_test_from_csv_file,
            results,
            progress_bar=progress_bar
        )

    return results


if __name__ == "__main__":

    csv_file_path = (
        r"C:\Users\gprak\Downloads\Github Repos\customers-10000.csv"
    )

    progress_bar = True

    rv = get_hypothesis_tests_from_csv_file(
        csv_file_path,
        progress_bar
    )

    pprint(rv)

    # Print number of processed columns
    print("\nTotal columns processed:", len(rv))
