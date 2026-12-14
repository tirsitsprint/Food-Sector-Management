Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")
folder = fso.GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = folder
' Run Python with no window (0 = hidden)
sh.Run """" & folder & "\venv\Scripts\pythonw.exe"" """ & folder & "\run_hidden.py""", 0, False
WScript.Sleep 3000
sh.Run "http://127.0.0.1:5000"