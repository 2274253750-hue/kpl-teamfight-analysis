def review_paths(bundle, item_image):
    film_frames = [frame['path'] for frame in bundle['frames']]
    source_frames = [frame['path'] for frame in bundle['source']]
    return film_frames + source_frames + [item_image]
