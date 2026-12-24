$ErrorActionPreference = "Stop"

$Root = "C:\Users\Admin\.gemini\antigravity\scratch\pttk-httt-quan-ly-phong-gym"
$DocxPath = Join-Path $Root "2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym.docx"
$PdfPath  = Join-Path $Root "2452010016_DoPhuPhi_PTTK_HTTT_QuanLyPhongGym.pdf"

Write-Output "=== OPENING MICROSOFT WORD COM ==="
$word = $null
$doc = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0

    $doc = $word.Documents.Open($DocxPath)

    Write-Output "Updating Fields, TOC, LOF, LOT..."
    $doc.Fields.Update() | Out-Null
    foreach ($toc in $doc.TablesOfContents) {
        $toc.Update() | Out-Null
    }
    foreach ($tof in $doc.TablesOfFigures) {
        $tof.Update() | Out-Null
    }
    foreach ($sec in $doc.Sections) {
        $sec.Headers.Item(1).Range.Fields.Update() | Out-Null
        $sec.Footers.Item(1).Range.Fields.Update() | Out-Null
    }
    $doc.Repaginate()

    # Second pass after TOC expands
    foreach ($toc in $doc.TablesOfContents) {
        $toc.UpdatePageNumbers() | Out-Null
    }
    foreach ($tof in $doc.TablesOfFigures) {
        $tof.UpdatePageNumbers() | Out-Null
    }
    $doc.Repaginate()

    # Measure total pages & per-section pages (wdStatisticPages=2, wdActiveEndAdjustedPageNumber=1, wdActiveEndPageNumber=3)
    $totalPages = $doc.ComputeStatistics(2)
    $secCount = $doc.Sections.Count
    Write-Output "Total sections: $secCount"
    Write-Output "TOTAL DOCUMENT PAGES: $totalPages"

    for ($i = 1; $i -le $secCount; $i++) {
        $s = $doc.Sections.Item($i)
        $startRange = $s.Range.Duplicate
        $startRange.Collapse(1) # wdCollapseStart
        $endRange = $s.Range.Duplicate
        $endRange.Collapse(0)   # wdCollapseEnd
        $endRange.MoveStart(1, -1) | Out-Null
        $pStart = $startRange.Information(3)
        $pEnd = $endRange.Information(3)
        $pSpan = $pEnd - $pStart + 1
        Write-Output "Section $i : physical pages $pStart .. $pEnd ($pSpan pages)"
    }

    # Find exact page of LỜI MỞ ĐẦU, KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN, TÀI LIỆU THAM KHẢO
    $refPageStart = $null
    $conclEndPage = $null
    $introStartPage = $null
    foreach ($p in $doc.Paragraphs) {
        $t = $p.Range.Text.Trim()
        if ($t -eq "LỜI MỞ ĐẦU" -and $null -eq $introStartPage) {
            $introStartPage = $p.Range.Information(3)
        }
        if ($t -eq "TÀI LIỆU THAM KHẢO" -and $null -eq $refPageStart) {
            $refPageStart = $p.Range.Information(3)
        }
    }
    if ($introStartPage -and $refPageStart) {
        $mainBodyPages = $refPageStart - $introStartPage
        Write-Output "MAIN BODY CONTENT PAGES (LỜI MỞ ĐẦU -> hết KẾT LUẬN): $mainBodyPages pages (physical $introStartPage .. $($refPageStart-1))"
        if ($mainBodyPages -lt 30) {
            Write-Error "FAIL: Main body content is only $mainBodyPages pages (< 30 minimum)!"
        }
    }

    # Save updated DOCX with cached TOC/LOF/LOT page numbers
    $doc.Save()
    Write-Output "Saved updated DOCX: $DocxPath"

    # Export PDF (wdFormatPDF = 17)
    $doc.ExportAsFixedFormat($PdfPath, 17)
    Write-Output "Exported PDF: $PdfPath"
}
finally {
    try { if ($doc -ne $null) { $doc.Close($false) | Out-Null } } catch {}
    try { if ($word -ne $null) { $word.Quit() | Out-Null } } catch {}
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()
}

$pdfInfo = Get-Item $PdfPath
$docxInfo = Get-Item $DocxPath
Write-Output ("DOCX size: {0:N0} bytes | PDF size: {1:N0} bytes" -f $docxInfo.Length, $pdfInfo.Length)

Write-Output "`n=== HTTP 200 CHECK ON ALL 14 EXTERNAL URLS ==="
$urls = @(
    "https://en.wikipedia.org/wiki/Information_system",
    "https://en.wikipedia.org/wiki/Systems_development_life_cycle",
    "https://www.visual-paradigm.com/guide/data-flow-diagram/what-is-data-flow-diagram/",
    "https://www.visual-paradigm.com/guide/data-modeling/what-is-entity-relationship-diagram/",
    "https://www.uml-diagrams.org/use-case-diagrams.html",
    "https://www.uml-diagrams.org/activity-diagrams.html",
    "https://www.uml-diagrams.org/sequence-diagrams.html",
    "https://www.uml-diagrams.org/class-diagrams-overview.html",
    "https://www.uml-diagrams.org/state-machine-diagrams.html",
    "https://learn.microsoft.com/en-us/office/troubleshoot/access/database-normalization-description",
    "https://learn.microsoft.com/en-us/sql/relational-databases/tables/primary-and-foreign-key-constraints?view=sql-server-ver17",
    "https://www.postgresql.org/docs/current/ddl-constraints.html",
    "https://top10.owasp.org/",
    "https://www.nngroup.com/articles/ten-usability-heuristics/"
)
$ok = 0
foreach ($u in $urls) {
    $res = curl.exe -s -o NUL -L -A "Mozilla/5.0" -w "%{http_code}" --max-time 12 $u
    if ($res -eq "200") { $ok++ }
    Write-Output "HTTP $res | $u"
}
Write-Output "URLs returning HTTP 200: $ok / $($urls.Count)"
