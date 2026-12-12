import time, random, sys
import threading, queue
import multiprocessing as mp

STOP = "__STOP__"

# Increase docs so timings are obvious
DOC_COUNT = 30

# IO and CPU knobs
IO_DELAY = 0.05          # retriever "network"
CPU_WORK = 6_000_00      # generator "heavy compute" per doc (tune)

def get_docs():
    return [(f"Doc{i}", f"Chunk text {i}") for i in range(1, DOC_COUNT + 1)]

def cpu_heavy(n: int) -> int:
    s = 0
    for i in range(n):
        s += (i * i) % 97
    return s

def format_answer(top):
    return "FINAL ANSWER (Top-K docs):\n" + "\n".join(
        [f"{doc_id} (score={score}): {text}" for score, doc_id, text in top]
    )

# -------------------- SEQ --------------------
def run_sequential():
    rng = random.Random(42)
    items = []
    for doc_id, text in get_docs():
        time.sleep(IO_DELAY)  # IO-bound retrieval
        score = round(rng.uniform(0.6, 0.99), 2)
        items.append((doc_id, score, text))
    print("[Retriever] done")

    top = []
    for doc_id, score, text in items:
        cpu_heavy(CPU_WORK)   # CPU-bound "LLM/rerank"
        top.append((score, doc_id, text))
        top.sort(reverse=True)
        top = top[:3]
    print("[Generator] done")
    return top

# -------------------- THREAD --------------------
def run_threading():
    rng = random.Random(42)
    q = queue.Queue()
    result_holder = []

    def retriever():
        for doc_id, text in get_docs():
            time.sleep(IO_DELAY)
            score = round(rng.uniform(0.6, 0.99), 2)
            q.put((doc_id, score, text))
        q.put(STOP)
        print("[Retriever] done")

    def generator():
        top = []
        while True:
            item = q.get()
            if item == STOP:
                break
            doc_id, score, text = item
            cpu_heavy(CPU_WORK)     # CPU-bound work (threads won't help much)
            top.append((score, doc_id, text))
            top.sort(reverse=True)
            top = top[:3]
        result_holder.append(top)
        print("[Generator] done")

    t1 = threading.Thread(target=retriever)
    t2 = threading.Thread(target=generator)
    t1.start(); t2.start()
    t1.join();  t2.join()

    return result_holder[0]

# -------------------- PROCESS (TOP-LEVEL) --------------------
def retriever_proc(out_q):
    rng = random.Random(42)
    for doc_id, text in get_docs():
        time.sleep(IO_DELAY)
        score = round(rng.uniform(0.6, 0.99), 2)
        out_q.put((doc_id, score, text))
    out_q.put(STOP)
    print("[Retriever] done")

def generator_proc(in_q, out_q):
    top = []
    while True:
        item = in_q.get()
        if item == STOP:
            break
        doc_id, score, text = item
        cpu_heavy(CPU_WORK)       # CPU-bound work (processes win)
        top.append((score, doc_id, text))
        top.sort(reverse=True)
        top = top[:3]
    out_q.put(top)
    print("[Generator] done")

def run_processing():
    q = mp.Queue()
    result_q = mp.Queue()

    p1 = mp.Process(target=retriever_proc, args=(q,))
    p2 = mp.Process(target=generator_proc, args=(q, result_q))

    p1.start(); p2.start()
    p1.join();  p2.join()

    return result_q.get()

# -------------------- MAIN --------------------
if __name__ == "__main__":
    mp.freeze_support()  # Windows safe

    mode = (sys.argv[1] if len(sys.argv) > 1 else "seq").lower()
    start = time.time()

    if mode == "seq":
        top = run_sequential()
    elif mode == "thread":
        top = run_threading()
    elif mode == "proc":
        top = run_processing()
    else:
        raise ValueError("Mode must be: seq | thread | proc")

    print("\n========================")
    print(format_answer(top))
    print("========================")
    print("Total time:", round(time.time() - start, 2), "sec | mode:", mode)