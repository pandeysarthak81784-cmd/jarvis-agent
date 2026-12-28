JARVIS AGENT - Boss ka personal assistant
========================================

Run:
  - Double-click dist\JarvisAgent\JarvisAgent.exe  (app)
  - Or run.bat (needs Python)
  - CLI mode: python main.py --cli

Features:
  - Voice + text commands
  - On start: speaks only "Good morning boss" + date + time
  - Voice on/off button; mic test button
  - Voice authentication: only your voice is obeyed (enroll first)
  - Open apps, files, folders, system tasks, screenshot, etc.
  - Type 'help' for command list

First run:
  1. Open app -> go to Voice tab -> "Enroll My Voice (5s)" and speak.
  2. After that, voice commands are verified against your voice.

Uninstall / remove:
  - Type command "uninstall" or click Settings -> Uninstall.
  - Or just delete the JarvisAgent folder. Nothing is installed system-wide,
    so deleting the folder removes everything and leaves your system clean.
  - No registry entries, no startup items, no system changes are made.

Commands (examples):
  system info
  open chrome
  open file C:\path\to\file.txt
  list C:\
  create file C:\temp\note.txt
  delete C:\temp\note.txt
  copy a.txt to b.txt
  move a.txt to folder\
  read C:\temp\note.txt
  write C:\temp\note.txt hello boss
  search files C:\ temp
  screenshot
  volume up / down / mute
  shutdown / restart / sleep / lock
  processes
  open url google.com
  search weather delhi
  help
  exit
