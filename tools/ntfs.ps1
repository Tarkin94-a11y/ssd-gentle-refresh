param([string]$PythonPath, [switch]$Modules, [switch]$Both)
$ErrorActionPreference='Stop'
if ($Both) {
 if ($Modules) {throw 'Use either -Both or -Modules'}
 & $PSCommandPath -PythonPath $PythonPath
 if ($LASTEXITCODE -ne 0) {exit $LASTEXITCODE}
 & $PSCommandPath -PythonPath $PythonPath -Modules
 exit $LASTEXITCODE
}
Set-Location -LiteralPath $PSScriptRoot
$run=Join-Path $PSScriptRoot ('run-'+[guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $run | Out-Null
$img=Join-Path $run 'isolated.vhdx'
$log=Join-Path $run 'lab.log'
function Write-LabLog($msg){Add-Content -LiteralPath $log -Value ("$(Get-Date -Format o) $msg") -Encoding UTF8}
$exitCode=1
try {
 if(!([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'Administrator required'}
 if((Get-PSDrive C).Free -lt 3GB){throw 'Insufficient free space'}
 $dp=Join-Path $run 'new.txt'
 if(Test-Path -LiteralPath $img){throw 'Image already exists'}
 @("create vdisk file=""$img"" maximum=1536 type=expandable","select vdisk file=""$img""","attach vdisk","exit") | Set-Content -LiteralPath $dp -Encoding ASCII
 $created=$true
 Write-LabLog 'Creating new isolated virtual disk'
 & "$env:SystemRoot\System32\diskpart.exe" /s $dp | Out-File (Join-Path $run 'diskpart.log')
 if($LASTEXITCODE -ne 0){throw 'Create/attach failed'}
 Start-Sleep -Seconds 2
 function Get-LabDisk {
   $image=Get-DiskImage -ImagePath $img
   if(!$image.Attached -or $image.ImagePath -ne $img){throw 'Image mismatch'}
   $d=$image | Get-Disk
   if(@($d).Count -ne 1 -or $d.IsBoot -or $d.IsSystem -or $d.Size -ne 1536MB -or [string]$d.BusType -ne 'File Backed Virtual' -or $d.Number -eq (Get-Partition -DriveLetter C).DiskNumber){throw "Unexpected disk $($d.BusType) $($d.Size)"}
   return $d
 }
 $disk=Get-LabDisk
 if($disk.PartitionStyle -ne 'RAW'){throw 'Expected fresh raw image'}
 Write-LabLog "New VHDX disk $($disk.Number) $($disk.BusType)"
 $disk | Initialize-Disk -PartitionStyle GPT -Confirm:$false
 $disk=Get-LabDisk
 $part=New-Partition -DiskNumber $disk.Number -UseMaximumSize -AssignDriveLetter
 if($part.DiskNumber -ne (Get-LabDisk).Number -or $part.DriveLetter -notmatch '^[D-Z]$'){throw 'Partition mismatch'}
 $v=Format-Volume -Partition $part -FileSystem NTFS -NewFileSystemLabel SGR100LAB -AllocationUnitSize 4096 -Confirm:$false
 if($v.FileSystemLabel -ne 'SGR100LAB' -or $v.DriveLetter -ne $part.DriveLetter -or (Get-Partition -DriveLetter $v.DriveLetter).DiskNumber -ne (Get-LabDisk).Number){throw 'Volume mismatch'}
 Write-LabLog "NTFS $($v.DriveLetter) $($v.Path)"
 $py=if($PythonPath){$PythonPath}else{(Get-Command python.exe).Source}
 $options = @()
 if ($Modules) {
   $options += '--modules'
   Write-LabLog 'Testing modular package'
 } else {
   Write-LabLog 'Testing standalone export'
 }
 & $py -I -S -B -X utf8 (Join-Path $PSScriptRoot 'probe.py') "$($v.DriveLetter):\" $disk.Number $v.Path $run @options
 $exitCode=$LASTEXITCODE
 Write-LabLog "Tests exited $exitCode"
} catch {Write-LabLog "$($_.Exception.Message) $($_.ScriptStackTrace)"}
finally {
 if($created -and (Test-Path -LiteralPath $img)){
  if((Get-DiskImage -ImagePath $img).Attached){Dismount-DiskImage -ImagePath $img | Out-Null}
  if((Get-DiskImage -ImagePath $img).Attached){throw 'Image still mounted'}
  if((Resolve-Path -LiteralPath $img).Path -eq $img -and (Split-Path -Parent $run) -eq $PSScriptRoot -and (Split-Path -Leaf $run) -match '^run-[a-f0-9]{32}$' -and (Split-Path -Leaf $img) -eq 'isolated.vhdx'){
    Remove-Item -LiteralPath $img
    Write-LabLog 'Test image detached and removed'
  }
 }
}
exit $exitCode


