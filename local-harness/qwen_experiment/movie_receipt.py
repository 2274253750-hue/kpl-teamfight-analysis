import os

def receipt_of(path):
    """
    给定电影路径，返回同级目录下的 log.json 路径。
    假设 movie.mp4 和 log.json 同级。
    """
    dir_path = os.path.dirname(path)
    log_path = os.path.join(dir_path, 'log.json')
    if not os.path.exists(log_path):
        raise FileNotFoundError(f"Log file not found: {log_path}")
    return log_path

def read_receipt(log_path):
    """
    读取 log.json 中的服务id和秒数。
    实际解析逻辑由 qwen_experiment.read_receipt 实现。
    """
    import qwen_experiment.read_receipt
    return qwen_experiment.read_receipt.read_receipt(log_path)

def get_receipt_from_movie(movie_path):
    """
    封装：将 movie_path 映射到 log.json，再读取二元组。
    """
    log_path = receipt_of(movie_path)
    return read_receipt(log_path)
