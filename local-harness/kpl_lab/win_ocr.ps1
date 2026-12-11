param([string]$ImagePath)

if (-not (Test-Path $ImagePath)) {
    Write-Error "Path does not exist: $ImagePath"
    exit 1
}

# Add necessary WinRT assembly
Add-Type -AssemblyName System.Runtime.WindowsRuntime

# Get SHA256 of input file
$sha256 = (Get-FileHash $ImagePath -Algorithm SHA256).Hash

try {
    # Create OCR engine using user profile languages
    $ocrEngine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()

    if (-not $ocrEngine) {
        Write-Error "Failed to create OCR engine"
        exit 1
    }

    # Asynchronously get StorageFile
    $storageFile = [Windows.Storage.StorageFile]::GetFileFromPathAsync($ImagePath).AsTask().MakeGenericMethod([System.Threading.Tasks.Task`1],[System.Threading.Tasks.Task`1])

    # Open read asynchronously
    $openRead = $storageFile.GetFileFromPathAsync().OpenReadAsync().AsTask().MakeGenericMethod([System.Threading.Tasks.Task`1],[System.Threading.Tasks.Task`1])

    # Create decoder
    $decoder = $openRead.BitmapDecoder.CreateAsync().AsTask().MakeGenericMethod([System.Threading.Tasks.Task`1],[System.Threading.Tasks.Task`1])

    # Get software bitmap
    $softwareBitmap = $decoder.GetSoftwareBitmapAsync().AsTask().MakeGenericMethod([System.Threading.Tasks.Task`1],[System.Threading.Tasks.Task`1])

    # Recognize text
    $ocrResult = $ocrEngine.RecognizeAsync($softwareBitmap).AsTask().MakeGenericMethod([System.Threading.Tasks.Task`1],[System.Threading.Tasks.Task`1])

    # Wait for results
    $ocrResult.Wait()

    # Parse result
    $text = $ocrResult.Result.Text
    $lines = $ocrResult.Result.Lines
    $language = $ocrResult.Result.Language

    # Output as JSON
    $result = @{
        text = $text
        lines = $lines
        language = $language
        sha256 = $sha256
    }

    Write-Output $result | ConvertTo-Json -Depth 10 -Compress

} catch {
    Write-Error "OCR failed: $_"
    exit 1
}
