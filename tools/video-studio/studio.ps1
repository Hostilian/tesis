param(
  [ValidateSet('Status','Studio','Prepare','Render','Demo','Review')] [string]$Action='Status',
  [string]$InputFile,
  [string]$Title='EDIT THIS TITLE',
  [string]$PythonPath,
  [switch]$Matte,
  [switch]$Overwrite
)
$ErrorActionPreference='Stop'
$root=Split-Path (Split-Path $PSScriptRoot)
$studio=Join-Path $root 'tools/video-studio'
$shared=Join-Path $HOME 'git/ventura-video-workflow-20261209/tools/video-studio/.venv/Scripts/python.exe'
if(!$PythonPath){
 $local=Join-Path $studio '.venv/Scripts/python.exe'
 if(Test-Path $local){$PythonPath=$local} elseif(Test-Path $shared){$PythonPath=$shared}
}
if($Action -eq 'Prepare'){
 if(!$InputFile){throw 'Specify a rights-cleared local video with -InputFile'}
 $InputFile=(Resolve-Path $InputFile).Path
}
if($Action -eq 'Review'){
 $scanner=Join-Path $HOME '.local/share/agent-improvement/review_sessions.py'
 if(!(Test-Path $scanner)){throw 'Local scanner is not installed'}
 $scope=if((Split-Path $root -Leaf) -match 'rota'){'rota'}elseif((Split-Path $root -Leaf) -match 'tesis'){'tesis'}else{throw 'Use explicit project scope with the scanner'}
 python $scanner --scope $scope
 if($LASTEXITCODE -ne 0){throw 'Review failed'}
 return
}
Push-Location $studio
try {
 switch($Action){
  'Status' {
   $pyOK=$false
   if($PythonPath -and (Test-Path $PythonPath)){
    & $PythonPath -c "import faster_whisper,mediapipe,cv2,av,yt_dlp; print('Python video dependencies import successfully')"
    $pyOK=$LASTEXITCODE -eq 0
   }
   [pscustomobject]@{studio=$studio;node=(Get-Command node -ErrorAction SilentlyContinue).Source;ffmpeg=(Get-Command ffmpeg -ErrorAction SilentlyContinue).Source;remotionInstalled=(Test-Path 'node_modules/remotion/package.json');pythonImportsPassed=$pyOK;projectExists=(Test-Path 'project.json')} | ConvertTo-Json
  }
  'Prepare' {
   if(!$PythonPath){throw 'Install the locked Python environment or specify -PythonPath'}
   $argsList=@('prepare.py',$InputFile,'--title',$Title)
   if($Matte){$argsList+='--matte'}
   if($Overwrite){$argsList+='--overwrite'}
   & $PythonPath @argsList
   if($LASTEXITCODE -ne 0){throw 'Prepare failed'}
  }
  'Studio' {
   if(Test-Path 'project.json'){& npm.cmd run studio -- --props=project.json}else{& npm.cmd run studio}
   if($LASTEXITCODE -ne 0){throw 'Studio failed'}
  }
  'Render' {& npm.cmd run render; if($LASTEXITCODE -ne 0){throw 'Render failed'}}
  'Demo' {& npm.cmd run demo; if($LASTEXITCODE -ne 0){throw 'Demo failed'}}
 }
} finally {Pop-Location}
