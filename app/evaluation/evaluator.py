from time import perf_counter

def retrieval_metrics(retrieved_ids: list[str], relevant_ids: set[str], k: int) -> dict:
    top = retrieved_ids[:k]
    recall = len(set(top) & relevant_ids) / len(relevant_ids) if relevant_ids else None
    reciprocal_rank = next((1 / i for i, item in enumerate(top, 1) if item in relevant_ids), 0.0) if relevant_ids else None
    return {"recall_at_k": recall, "mean_reciprocal_rank": reciprocal_rank}

def timed_retrieval(fn, *args, **kwargs):
    start = perf_counter(); result = fn(*args, **kwargs)
    return result, (perf_counter() - start) * 1000
