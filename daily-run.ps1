# ============================================================
# daily-run.ps1
# 매일 아침 실행: 오늘의 경제뉴스 대본 생성 -> 영상 자동 제작
# 반드시 econ-video-automation 프로젝트 폴더 안에 넣어주세요.
# ============================================================

Set-Location -Path $PSScriptRoot

if (-not (Test-Path "logs")) {
    New-Item -ItemType Directory -Path "logs" | Out-Null
}

$logFile = "logs\daily-run-log.txt"

"[$(Get-Date)] 자동 실행 시작" | Out-File -FilePath $logFile -Append -Encoding utf8

$prompt = "오늘 날짜 기준으로 최신 경제 뉴스를 조사해서, daily-econ-news-video 스킬 형식에 맞는 2분짜리 단일 주제 딥다이브 경제뉴스 대본을 작성해줘. 숫자로 시작하는 훅 + 반전/질문 구조를 지켜줘. 완성된 대본을 이 프로젝트 폴더의 script.txt 파일로 저장해줘. 그 다음 반드시 'python run_pipeline.py script.txt' 명령어를 실행해서 영상까지 만들어줘. 에러가 나면 에러 내용을 그대로 출력해줘."

try {
    claude -p $prompt --allowedTools "Bash,Read,Write,Edit,WebSearch,WebFetch" --permission-mode acceptEdits --output-format text 2>&1 |
        Out-File -FilePath $logFile -Append -Encoding utf8
    "[$(Get-Date)] 자동 실행 종료 (성공)" | Out-File -FilePath $logFile -Append -Encoding utf8
} catch {
    "[$(Get-Date)] 오류 발생: $_" | Out-File -FilePath $logFile -Append -Encoding utf8
}

Write-Host "완료! logs\daily-run-log.txt 와 output 폴더를 확인하세요."
