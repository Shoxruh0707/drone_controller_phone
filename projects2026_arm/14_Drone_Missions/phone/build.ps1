param(
    [string]$Sdk = $env:ANDROID_HOME,
    [string]$JavaHome = $env:JAVA_HOME
)

$ErrorActionPreference = 'Stop'
if (-not $Sdk) { throw 'Set ANDROID_HOME or pass -Sdk pointing to the Android SDK.' }
if ($JavaHome) { $env:JAVA_HOME = $JavaHome }
$tools = Join-Path $Sdk 'build-tools/36.0.0'
$platform = Join-Path $Sdk 'platforms/android-36/android.jar'
$out = Join-Path $PSScriptRoot 'build'
$classes = Join-Path $out 'classes'
$dex = Join-Path $out 'dex'
$testClasses = Join-Path $out 'test-classes'
New-Item -ItemType Directory -Force $classes,$dex,$testClasses | Out-Null

function Invoke-BuildTool($Program, [string[]]$Arguments) {
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program exited with code $LASTEXITCODE" }
}

function Java-Tool($Name) {
    if ($JavaHome) { Join-Path $JavaHome "bin/$Name.exe" } else { $Name }
}

$javac = Java-Tool javac
$protocol = Join-Path $PSScriptRoot 'src/Protocol.java'
$activity = Join-Path $PSScriptRoot 'src/MainActivity.java'
$java = Java-Tool java
Invoke-BuildTool $javac @('--release','11','-d',$testClasses,$protocol,(Join-Path $PSScriptRoot 'test/ProtocolTest.java'))
Invoke-BuildTool $java @('-cp',$testClasses,'soc3050.drone.ProtocolTest')
Invoke-BuildTool $javac @('--release','11','-cp',$platform,'-d',$classes,$protocol,$activity)
$inputs = @(Get-ChildItem $classes -Recurse -Filter '*.class' | ForEach-Object FullName)
Invoke-BuildTool $java (@('-cp',(Join-Path $tools 'lib/d8.jar'),'com.android.tools.r8.D8',
    '--lib',$platform,'--min-api','23','--output',$dex) + $inputs)

$manifest = Join-Path $PSScriptRoot 'AndroidManifest.xml'
$base = Join-Path $out 'base.apk'
$aligned = Join-Path $out 'aligned.apk'
$apk = Join-Path $out 'soc3050-drone.apk'
Invoke-BuildTool (Join-Path $tools 'aapt2.exe') @('link','-I',$platform,'--manifest',$manifest,'-o',$base)
Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive = [IO.Compression.ZipFile]::Open($base, 'Update')
try {
    [IO.Compression.ZipFileExtensions]::CreateEntryFromFile($archive,(Join-Path $dex 'classes.dex'),'classes.dex') | Out-Null
} finally { $archive.Dispose() }
Invoke-BuildTool (Join-Path $tools 'zipalign.exe') @('-f','4',$base,$aligned)

$key = Join-Path $out 'debug.keystore'
if (-not (Test-Path -LiteralPath $key)) {
    Invoke-BuildTool (Java-Tool keytool) @('-genkeypair','-keystore',$key,'-storepass','android','-keypass','android',
        '-alias','androiddebugkey','-keyalg','RSA','-keysize','2048','-validity','10000','-dname','CN=SOC3050 Debug')
}
$signer = Join-Path $tools 'lib/apksigner.jar'
Invoke-BuildTool $java @('-jar',$signer,'sign','--ks',$key,'--ks-pass','pass:android','--out',$apk,$aligned)
Invoke-BuildTool $java @('-jar',$signer,'verify','--verbose',$apk)
Write-Output $apk
