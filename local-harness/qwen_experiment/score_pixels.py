def review_pixels(frame_paths, label, out_dir):
    from qwen_experiment.score_frames import paths_for
    from local_harness import Registry, load_plugin
    r = Registry()
    load_plugin('kpl_lab/crop_review.py', r)
    return r.invoke('review_pixels', dict(frame_paths=frame_paths, label=label, out_dir=out_dir))
