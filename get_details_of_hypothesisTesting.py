from statbasket import StatBasket, StatMe
from pprint import pprint
import multiprocessing
from mpire import WorkerPool

def get_ci_details(tuple_of_data, cl):
    ci = StatMe.get_ci(tuple_of_data,cl = cl)
    moe = StatMe.get_moe(tuple_of_data)
    return {"confidence_interval": ci, "list_of_data": list(tuple_of_data), "confidence_level": cl, "margin_of_error": moe}

def get_details(tuple_of_data, cl_list, progress_bar):
    basket = StatBasket(tuple_of_data)
    rv = basket.describe()
    results = []
    for cl in cl_list:
        my_dict = {
            "tuple_of_data": tuple_of_data,
            "cl": cl
        }
        results.append(my_dict)
    num_cores = max(multiprocessing.cpu_count()//2,1)
    with WorkerPool(n_jobs=num_cores,daemon=False) as pool:
        results = pool.map(get_ci_details, results, progress_bar = progress_bar)
    return {"description_details":rv, "results":results}

def get_all_details(list_of_tuples, cl_list, progress_bar):
    cl_list = sorted(cl_list, reverse=True)
    results = []
    for my_tuple in list_of_tuples:
        my_dict = {
            "tuple_of_data": my_tuple,
            "cl_list": cl_list,
            "progress_bar": progress_bar
        }
        results.append(my_dict)
    num_cores = max(multiprocessing.cpu_count()//2,1)
    with WorkerPool(n_jobs=num_cores,daemon=False) as pool:
        results = pool.map(get_details, results, progress_bar = progress_bar)
    return results

if __name__ == "__main__":
    list_of_data = [
        (1.1, 2, 3), 
        (4, 5, 6), 
        (7, 8, 99)
    ]
    cl_list = [0.95, 0.99]
    progress_bar = True
    all_details = get_all_details(list_of_data, cl_list, progress_bar)
    pprint(all_details)
