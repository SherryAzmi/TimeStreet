Add-Type -AssemblyName System.Drawing
$names = 'pol_stand','pol_walk0','pol_walk1','pol_walk2','pol_walk3'
$out = New-Object System.Drawing.Bitmap 1500, 1320
$g = [System.Drawing.Graphics]::FromImage($out)
for ($i = 0; $i -lt $names.Count; $i++) {
  $img = [System.Drawing.Image]::FromFile("$PSScriptRoot\shots\dr_$($names[$i]).png")
  $g.DrawImage($img, (New-Object System.Drawing.Rectangle (($i % 2) * 750), ([math]::Floor($i / 2) * 440), 750, 440), (New-Object System.Drawing.Rectangle 12, 143, 1495, 860), [System.Drawing.GraphicsUnit]::Pixel)
  $img.Dispose()
}
$out.Save("$PSScriptRoot\shots\pol_sheet.png"); $g.Dispose(); $out.Dispose()
