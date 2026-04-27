import time
import numpy as np

py_list = list(range(1000000))
start = time.time()
py_result = [x * 2 for x in py_list]

print(f"python 耗时：{time.time() - start:.4f}s")

np_arr = np.arange(1000000)
start_np = time.time()
np_result = np_arr * 2
print(f"np耗时: {time.time() - start_np:.4f}s")