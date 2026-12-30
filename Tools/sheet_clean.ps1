Add-Type -AssemblyName System.Drawing
$names = 'end_1_street','end_2_quote','end_3_walk','end_4_play','end_5_sit','end_5c_sit','end_6_last_card','end_7_result'
$out = New-Object System.Drawing.Bitmap 1500, 1760
$g = [System.Drawing.Graphics]::FromImage($out)
for ($i = 0; $i -lt $names.Count; $i++) {
  $img = [System.Drawing.Image]::FromFile("$PSScriptRoot\shots\dr_$($names[$i]).png")
  $g.DrawImage($img, (New-Object System.Drawing.Rectangle (($i % 2) * 750), ([math]::Floor($i / 2) * 440), 750, 440), (New-Object System.Drawing.Rectangle 12, 143, 1495, 860), [System.Drawing.GraphicsUnit]::Pixel)
  $img.Dispose()
}
$out.Save("$PSScriptRoot\shots\clean_sheet.png"); $g.Dispose(); $out.Dispose()
