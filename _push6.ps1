robocopy 'D:\deepseek_work_place\pmsm_servo' 'E:\self_project\odrive-x2212-servo' /E /XD .git .pv3 .pv4 .pv5 .pv6 .pv7 _tmpmodel __pycache__ /NFL /NDL /NJH /NJS /NP | Out-Null
cd 'E:\self_project\odrive-x2212-servo'
git add -A
$n = (git status --porcelain | Measure-Object).Count
Write-Output ('changed: ' + $n)
git commit -q -F 'E:\self_project\msg5.txt'
for ($i=1; $i -le 3; $i++) {
  git push origin main 2>&1 | Out-String
  if ($LASTEXITCODE -eq 0) { Write-Output 'PUSH_OK'; break }
  Start-Sleep -Seconds 6
}
git log --oneline -1