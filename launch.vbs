' Hidden launcher: runs tray_server.pyw with python.exe, no console window.
' Usage: wscript launch.vbs "C:\path\to\python.exe"
Dim sh, fso, dir, py
Set sh = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
dir = fso.GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = dir
If WScript.Arguments.Count >= 1 Then
    py = WScript.Arguments(0)
Else
    py = "python.exe"
End If
sh.Run """" & py & """ """ & dir & "\tray_server.pyw""", 0, False
