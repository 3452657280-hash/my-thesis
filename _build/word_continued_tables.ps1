param([string]$Docx)
# Add "continued table" labels after Word has paginated the document, then save it in place.
# School rule (bian xie ge shi gui fan 7.2): a table that runs onto the next page repeats its header row and
# carries "<xu biao>X-Y" at the top right. For every captioned data table that spans pages: split it before the
# first row that starts on a new page, turn the empty paragraph Word inserts between the two parts into a
# right-aligned "<xu biao>X-Y" (same font as the caption, kept with the next row), and copy the header row to the
# top of the second part. The second part is checked again, so tables longer than two pages get several labels.
# Run it BEFORE updating the TOC (labels shift the body text). Pass an ASCII path.
# Keep this file ASCII-only: Windows PowerShell 5 reads BOM-less UTF-8 as ANSI, so Chinese text is built from code points.
$ErrorActionPreference = 'Stop'
$XU = [string][char]0x7EED      # xu (continued)
$BIAO = [string][char]0x8868    # biao (table)
$capRe = '^(?:' + $XU + ')?' + $BIAO + '\s*(\d+(?:-\d+)?)'

function Get-Caption($tbl) {
    $prev = $tbl.Range.Previous(4, 1)   # wdParagraph: Range of the paragraph right before the table
    if ($prev -eq $null) { return $null }
    $m = [regex]::Match($prev.Text.Trim(), $capRe)
    if (-not $m.Success) { return $null }
    return @{ Para = $prev; Num = $m.Groups[1].Value; Text = $prev.Text.Trim() }
}

$full = (Resolve-Path $Docx).Path
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
$doc = $null
try {
    $doc = $w.Documents.Open($full)
    $doc.ActiveWindow.View.Type = 3
    $splits = 0
    $ti = 1
    while ($ti -le $doc.Tables.Count) {
        $t = $doc.Tables.Item($ti)
        $cap = Get-Caption $t
        if ($cap -eq $null -or -not $t.Uniform -or $t.Rows.Count -lt 3) { $ti++; continue }
        $doc.Repaginate()
        # wdActiveEndPageNumber (3) counts physical pages from the start of the document
        $p1 = $t.Rows.Item(1).Range.Information(3)
        $cut = 0
        for ($r = 2; $r -le $t.Rows.Count; $r++) {
            if ($t.Rows.Item($r).Range.Information(3) -ne $p1) { $cut = $r; break }
        }
        if ($cut -eq 0) { $ti++; continue }
        if ($cut -eq 2) {
            "WARNING: header row of {0} is alone at the bottom of page {1}; not split" -f $cap.Text, $p1
            $ti++
            continue
        }
        $new = $t.Split($cut)
        $gap = $doc.Range($t.Range.End, $t.Range.End).Paragraphs.Item(1)
        $gap.Range.InsertBefore($XU + $BIAO + $cap.Num)
        $gap.Format = $cap.Para.ParagraphFormat   # $cap.Para is a Range: caption spacing ...
        $gap.Format.Alignment = 2                  # ... but right-aligned (wdAlignParagraphRight)
        $gap.Format.KeepWithNext = -1
        $gap.Format.PageBreakBefore = 0
        $gap.Range.Font = $cap.Para.Font.Duplicate
        $row = $new.Rows.Add($new.Rows.Item(1))
        for ($c = 1; $c -le $t.Columns.Count; $c++) {
            $src = $t.Cell(1, $c).Range
            $dst = $new.Cell(1, $c).Range
            $doc.Range($dst.Start, $dst.End - 1).FormattedText = $doc.Range($src.Start, $src.End - 1).FormattedText
            $new.Cell(1, $c).Range.ParagraphFormat = $src.ParagraphFormat
        }
        $row.HeadingFormat = -1
        $row.AllowBreakAcrossPages = 0
        $rule = $row.Borders.Item(-3)      # wdBorderBottom: the thin rule under the header
        $rule.LineStyle = 1
        $rule.LineWidth = 6                # wdLineWidth075pt
        $splits++
        "split {0} before row {1} (page {2})" -f $cap.Text, $cut, $p1
        $ti++                               # next table is the second part; it is checked again
    }
    $doc.Repaginate()
    foreach ($t in $doc.Tables) {
        $cap = Get-Caption $t
        if ($cap -eq $null -or -not $t.Uniform) { continue }
        $a = $t.Rows.Item(1).Range.Information(3)
        $z = $t.Rows.Item($t.Rows.Count).Range.Information(3)
        if ($a -ne $z) { "STILL SPANS PAGES: {0} ({1}-{2})" -f $cap.Text, $a, $z }
    }
    "continued-table splits=" + $splits
    $doc.Save()
} finally {
    if ($doc -ne $null) {
        $doc.Saved = $true
        $doc.Close(0)
    }
    $w.Quit()
}
