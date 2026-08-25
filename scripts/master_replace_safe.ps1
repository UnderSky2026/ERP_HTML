# ファイル名: master_replace_safe.ps1
# 説明: ログ出力＋空フォルダ安全チェック付きマスタスクリプト

$csvPath = ".\master_replace_list.csv"
$logPath = ".\master_replace_log.txt"

if (-Not (Test-Path $csvPath)) {
    Write-Host "CSVファイル $csvPath が見つかりません。作成してから再実行してください。"
    exit
}

# ログ開始
Add-Content $logPath ("`n===== 実行開始: $(Get-Date) =====`n")

$steps = Import-Csv $csvPath

foreach ($step in $steps) {
    Write-Host "ステップ $($step.Step): $($step.ScriptName)"
    Write-Host "  対象ファイル: $($step.TargetFile)"
    Write-Host "  順序依存: $($step.Dependency)"
    Write-Host "  備考: $($step.Remarks)"
    
    $answer = Read-Host "このステップを実行しますか？ (y/n/exit)"
    if ($answer -eq "exit") {
        Write-Host "スクリプトを終了します。"
        Add-Content $logPath ("[$(Get-Date)] スクリプト終了：ユーザー操作による中断")
        break
    } elseif ($answer -ne "y") {
        Write-Host "このステップはスキップされました。次へ..."
        Add-Content $logPath ("[$(Get-Date)] ステップ $($step.Step) スキップ：ユーザー選択")
        continue
    }

    # 対象ファイル存在確認
    $targetExists = Get-ChildItem -Path $step.TargetFile -ErrorAction SilentlyContinue
    if (-Not $targetExists) {
        Write-Host "対象ファイルが存在しません。スキップします。"
        Add-Content $logPath ("[$(Get-Date)] ステップ $($step.Step) スキップ：対象ファイルなし ($($step.TargetFile))")
        continue
    }

    # スクリプト実行
    $scriptPath = ".\" + $step.ScriptName
    if (Test-Path $scriptPath) {
        Write-Host "実行中: $scriptPath"
        try {
            & $scriptPath
            Write-Host "$scriptPath の実行が完了しました。"
            Add-Content $logPath ("[$(Get-Date)] ステップ $($step.Step) 実行成功: $($step.ScriptName)")
        } catch {
            Write-Host "エラー発生: $($_.Exception.Message)"
            Add-Content $logPath ("[$(Get-Date)] ステップ $($step.Step) 実行失敗: $($step.ScriptName) - $($_.Exception.Message)")
        }
    } else {
        Write-Host "$scriptPath が存在しません。スキップします。"
        Add-Content $logPath ("[$(Get-Date)] ステップ $($step.Step) スキップ：スクリプトなし ($($step.ScriptName))")
    }

    Write-Host ""
}

Add-Content $logPath ("===== 実行終了: $(Get-Date) =====`n")
Write-Host "全ステップの処理が完了しました。ログは $logPath に記録されています。"