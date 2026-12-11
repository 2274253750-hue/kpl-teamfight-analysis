import numpy as np

def lag_windows(x, y):
    # Validate inputs
    if len(x) == 0 or len(y) == 0:
        return []
    if x.dtype != np.float32 and x.dtype != np.float64:
        x = x.astype(np.float64)
    if y.dtype != np.float32 and y.dtype != np.float64:
        y = y.astype(np.float64)
    
    # Ensure 8000 Hz sampling
    sample_rate = 8000.0
    # Compute common duration in seconds
    common_duration = min(len(x), len(y)) / sample_rate
    # Window centers: 25%, 50%, 75%
    center_seconds = [common_duration * 0.25, common_duration * 0.5, common_duration * 0.75]
    # Window duration: 0.5 seconds -> sample count
    window_samples = int(0.5 * sample_rate)
    # Max lag in seconds: ±0.20 seconds -> sample count
    max_lag_samples = int(0.20 * sample_rate)
    # Max lag in samples (positive = y delayed)
    lag_range = range(-max_lag_samples, max_lag_samples + 1)
    
    results = []
    for center_sec in center_seconds:
        # Calculate start sample for this window
        start_sample = int(center_sec * sample_rate - window_samples / 2)
        # Ensure window stays within bounds
        if start_sample < 0:
            start_sample = 0
        if start_sample + window_samples > len(x):
            # Adjust to end if window exceeds x
            start_sample = len(x) - window_samples
            if start_sample < 0:
                start_sample = 0
        # Extract x window
        x_window = x[start_sample:start_sample + window_samples]
        # Skip if too short or all silent (below tolerance)
        if len(x_window) < 10 or np.max(np.abs(x_window)) < 1e-6:
            continue
        # Extract y window (will be shifted)
        y_window = y.copy()
        best_corr = -1.0
        best_lag = 0
        zero_corr = np.corrcoef(x_window, y_window)[0, 1] if len(x_window) > 0 and len(y_window) > 0 else 0.0
        
        # Try each lag
        for lag in lag_range:
            # Avoid negative lags causing wraparound in shifted y
            y_shifted = np.roll(y_window, lag)
            # Only use real overlapping samples
            overlap_start = max(0, -lag)
            overlap_end = min(len(y_shifted), len(x_window))
            if overlap_start >= overlap_end:
                continue
            # Extract overlapping portions
            x_overlap = x_window[overlap_start:overlap_end]
            y_overlap = y_shifted[overlap_start:overlap_end]
            if len(x_overlap) == 0 or len(y_overlap) == 0:
                continue
            # Compute correlation
            x_mean = np.mean(x_overlap)
            y_mean = np.mean(y_overlap)
            x_norm = x_overlap - x_mean
            y_norm = y_overlap - y_mean
            corr = np.sum(x_norm * y_norm) / (np.sqrt(np.sum(x_norm**2)) * np.sqrt(np.sum(y_norm**2)) + 1e-10)
            if corr > best_corr:
                best_corr = corr
                best_lag = lag
        
        # Compute actual lag in seconds
        lag_seconds = best_lag / sample_rate
        # Add to results
        results.append({
            "center_seconds": center_sec,
            "lag_samples": best_lag,
            "lag_seconds": lag_seconds,
            "best_corr": best_corr,
            "zero_corr": zero_corr
        })
    
    return results
