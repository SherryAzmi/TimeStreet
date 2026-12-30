Add-Type -AssemblyName System.Drawing
$names = 'fc_ear_side','fc_ear_front','fc_ear_back','fc_call','fc_text','fc_back','fc_watch','fc_face0','fc_say0','fc_say1','fc_say2','fc_say3'
$out = New-Object System.Drawing.Bitmap 1500, 2640
$g = [System.Drawing.Graphics]::FromImage($out)
for ($i = 0; $i -lt $names.Count; $i++) {
  $img = [System.Drawing.Image]::FromFile("$PSScriptRoot\shots\dr_$($names[$i]).png")
  $g.DrawImage($img, (New-Object System.Drawing.Rectangle (($i % 2) * 750), ([math]::Floor($i / 2) * 440), 750, 440), (New-Object System.Drawing.Rectangle 12, 143, 1495, 860), [System.Drawing.GraphicsUnit]::Pixel)
  $img.Dispose()
}
$out.Save("$PSScriptRoot\shots\fc_sheet.png"); $g.Dispose(); $out.Dispose()
