from qwen_experiment.intersection_area import intersection_area

def layout_overlap():
    # 比赛区边界
    match_area = (25, 105, 1369, 861)
    # 各元素边界
    subtitle = (24, 878, 1371, 1057)
    chart = (1392, 104, 1897, 389)
    map_area = (1392, 402, 1897, 749)
    
    # 计算相交面积
    subtitle_area = intersection_area(match_area, subtitle)
    chart_area = intersection_area(match_area, chart)
    map_area = intersection_area(match_area, map_area)
    
    # 计算间距（实际边界相减）
    bottom_gap = 878 - 861  # subtitle底边 - 比赛区底边
    right_gap = 1392 - 1369      # 比赛区右边界 - 图表右边界
    # 注意：题目中“间距是实际矩形边界相减”，这里按字面理解，但 bottom_gap 是“字幕在比赛区下方”，right_gap 是“比赛区在图表右边”，所以保持原逻辑。
    
    return {
        'subtitle_area': subtitle_area,
        'chart_area': chart_area,
        'map_area': map_area,
        'bottom_gap': bottom_gap,
        'right_gap': right_gap
    }
