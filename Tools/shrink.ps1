param([string]$out,[int]$cols,[string[]]$names)
Add-Type -AssemblyName System.Drawing
$w=640;$h=360;$rows=[Math]::Ceiling($names.Count/$cols)
$b=New-Object Drawing.Bitmap ($w*$cols),($h*$rows);$g=[Drawing.Graphics]::FromImage($b);$g.InterpolationMode='HighQualityBicubic'
for($i=0;$i -lt $names.Count;$i++){ $p=Join-Path 'C:\ohq\unreal\Shahrat\Tools\shots' ($names[$i]+'.png'); if(Test-Path $p){$im=[Drawing.Image]::FromFile($p);$g.DrawImage($im,($i%$cols)*$w,[Math]::Floor($i/$cols)*$h,$w,$h);$im.Dispose()} }
$b.Save("C:\ohq\unreal\Shahrat\Tools\shots\$out.png");$b.Dispose()
