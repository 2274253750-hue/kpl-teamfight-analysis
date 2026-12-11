import os

def find_new_images(candidate_list, historical_lists):
    # Convert historical_lists to a set of paths for O(1) lookup
    historical_set = {path for path, _ in historical_lists}
    
    # We need to preserve the original (path, bytes) tuple for the first occurrence of each path
    # and return them in the original order of first appearance.
    new_images = []
    seen_paths = set()  # To track which paths we've already added to new_images
    
    for item in candidate_list:
        path, bytes_ = item
        # Only consider if not in historical set and not already added
        # Also check if the file actually exists
        if path not in historical_set and path not in seen_paths and os.path.exists(path):
            seen_paths.add(path)
            new_images.append(item)  # Append the original tuple (path, bytes_)
    
    return new_images
