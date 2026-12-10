Check conventional memory usage: run `mem /c /p`. It lists what each driver and TSR uses, one page at a time.
---
To free conventional memory, load DOS and drivers high. In CONFIG.SYS use `DEVICE=C:\DOS\HIMEM.SYS`, `DEVICE=C:\DOS\EMM386.EXE NOEMS`, and `DOS=HIGH,UMB`. Use `DEVICEHIGH=` for drivers and `LH` before TSRs in AUTOEXEC.BAT.
