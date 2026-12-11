$conditions = @()

# 处理 1419 (JSON 数组，全部两项)
(Get-Content experiment_bootstrap/1419.response.txt -Encoding UTF8 | ConvertFrom-Json) | ForEach-Object {
    $conditions += [PSCustomObject]@{
        Source = "1419"
        ConditionName = $_.config_name
        SkillCount = $_.skill_paths.Count
        SkillPaths = [string]::Join("`t", $_.skill_paths)
    }
}

# 处理 1423 (JSON 数组，只取索引0)
(Get-Content experiment_bootstrap/1423.response.txt -Encoding UTF8 | ConvertFrom-Json)[0] | ForEach-Object {
    $conditions += [PSCustomObject]@{
        Source = "1423"
        ConditionName = $_.config_name
        SkillCount = $_.skill_paths.Count
        SkillPaths = [string]::Join("`t", $_.skill_paths)
    }
}

# 处理 1430 (JSON 对象，含 config_name 和 skill_paths)
(Get-Content experiment_bootstrap/1430.response.txt -Encoding UTF8 | ConvertFrom-Json) | ForEach-Object {
    $conditions += [PSCustomObject]@{
        Source = "1430"
        ConditionName = $_.config_name
        SkillCount = $_.skill_paths.Count
        SkillPaths = [string]::Join("`t", $_.skill_paths)
    }
}

# 导出为 TSV
$conditions | Select-Object Source, ConditionName, SkillCount, SkillPaths |
Export-Csv experiment_bootstrap/1440.conditions.tsv -NoTypeInformation -Delimiter "`t" -Encoding UTF8
