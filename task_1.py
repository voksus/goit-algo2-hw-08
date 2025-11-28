import random
import time
from collections import OrderedDict

class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        # OrderedDict використовуємо як сховище: 
        # Ключ = (left, right), Значення = сума
        self.cache = OrderedDict()

    def get(self, key):
        if key not in self.cache:
            return -1
        # Якщо ключ є, переміщуємо його в кінець (бо він тепер "свіжий")
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        # Додаємо або оновлюємо значення і переміщуємо в кінець
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        # Якщо перевищили ліміт, видаляємо найстаріший елемент (перший)
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)

    def invalidate(self, index):
        # Лінійний прохід, як просили в умові
        # Видаляємо ті діапазони, які включають цей індекс
        keys_to_remove = []
        for key in self.cache:
            left, right = key
            if left <= index <= right:
                keys_to_remove.append(key)

        for key in keys_to_remove:
            del self.cache[key]


# --- Функції для завдання ---

def range_sum_no_cache(array, left, right):
    # R + 1, щоб включити правий елемент
    return sum(array[left : right + 1])

def update_no_cache(array, index, value):
    array[index] = value

# Створюємо глобальний екземпляр кешу, як передбачається логікою завдання
# (або можна передавати його як аргумент, але в умові фіксовані сигнатури функцій)
K = 1000
cache = LRUCache(K)

def range_sum_with_cache(array, left, right):
    key = (left, right)
    # 1. Шукаємо в кеші
    result = cache.get(key)

    # 2. Якщо промах (-1), рахуємо і зберігаємо
    if result == -1:
        result = sum(array[left : right + 1])
        cache.put(key, result)

    return result

def update_with_cache(array, index, value):
    # 1. Оновлюємо реальний масив
    array[index] = value
    # 2. Чистимо кеш від "протухлих" даних
    cache.invalidate(index)

# --- Генератор тестових даних (з умови) ---
def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    # hot - це список з 30 діапазонів, які будуть запитувати найчастіше
    hot = [(random.randint(0, n//2), random.randint(n//2, n-1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:
            idx = random.randint(0, n-1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:
            if random.random() < p_hot:
                left, right = random.choice(hot)
            else:
                left = random.randint(0, n-1)
                right = random.randint(left, n-1)
            queries.append(("Range", left, right))
    return queries

# --- Головна частина ---
if __name__ == "__main__":
    N = 100_000
    Q = 50_000

    print("\033c (0) Генеруємо масив та запити...", end='', flush=True)
    data_array = [random.randint(1, 100) for _ in range(N)]
    queries = make_queries(N, Q)

    print('\033c (1) Початок тесту БЕЗ кешу...', end='', flush=True)
    start_time = time.time()
    for query in queries:
        if query[0] == "Range":
            range_sum_no_cache(data_array, query[1], query[2])
        else:
            update_no_cache(data_array, query[1], query[2])
    no_cache_time = time.time() - start_time

    print('\033c (2) Тепер тест З кешем...', end='', flush=True)
    # Важливо: очистити кеш перед тестом (створюємо новий)
    cache = LRUCache(K) 

    start_time = time.time()
    for query in queries:
        if query[0] == "Range":
            range_sum_with_cache(data_array, query[1], query[2])
        else:
            update_with_cache(data_array, query[1], query[2])
    with_cache_time = time.time() - start_time

    print('\033cРезультати:')
    print(f"Без кешу : {no_cache_time:.2f} c")
    print(f"LRU-кеш  : {with_cache_time:.2f} c  (прискорення ×{no_cache_time / with_cache_time:.2f})")