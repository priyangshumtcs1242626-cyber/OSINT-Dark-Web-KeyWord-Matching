
JAVA_EXECUTABLE_PATH=ReadIni (WScript.Arguments(0), "JAVA_EXECUTABLE_PATH")
JAVA_MINIMUM_VERSION=ReadIni (WScript.Arguments(0), "JAVA_MINIMUM_VERSION")
JAVA_BITNESS_REQUIRED=CInt(ReadIni (WScript.Arguments(0), "JAVA_BITNESS_REQUIRED"))

ErrorMessage=""

Dim objShell
Set objShell = WScript.CreateObject("WScript.Shell")
strWinDir = objShell.ExpandEnvironmentStrings("%WINDIR%")

RunJREApplication WScript.Arguments(1)

Sub RunJREApplication(argument)

	curLocale= GetLocale()
        SetLocale(1033)
        IS_JAVA_FOUND = VerifyJRE(JAVA_EXECUTABLE_PATH, JAVA_MINIMUM_VERSION, JAVA_BITNESS_REQUIRED)
	SetLocale(curLocale)

        If(IS_JAVA_FOUND) Then
                Set objShell = WScript.CreateObject("WScript.Shell")

		argument=Replace(argument,"__HOMEPATH__", Chr(34) & objShell.ExpandEnvironmentStrings( "%HOMEPATH%" ) & Chr(34))
		argument=Replace(argument,"@@", Chr(34))
		strCommand = "" & strWinDir & "\System32\cmd /S /c "" " & JAVA_EXECUTABLE_PATH & " " & argument & " 2>&1 "" "

                Set objExecObject = objShell.Exec(strCommand)
                input=""
                Do While Not objExecObject.StdOut.AtEndOfStream
                	input = objExecObject.StdOut.Read(1)
                	Wscript.stdout.Write input
                Loop

        else
                Wscript.Echo ErrorMessage
        End If
End Sub

Function VerifyJRE( JAVA_PATH, JAVA_MIN_VERSION, JAVA_BITNESS ) 

	IS_VALID_JRE=0
	Set objFS = CreateObject("Scripting.FileSystemObject")
	
	If(objFS.FileExists(REPLACE(JAVA_PATH,"""","")))	Then
			
			JRE_BITNESS_FOUND=32          ' Set default to 32-bit 
			strCommand = "cmd /S /c "" " & JAVA_PATH & " -version 2>&1""" 
			
			Set objShell = WScript.CreateObject("WScript.Shell")
			Set objExecObject = objShell.Exec(strCommand )
			Do While Not objExecObject.StdOut.AtEndOfStream
				strText = objExecObject.StdOut.ReadAll()
				strText = REPLACE(strText,vbCrlf,Chr(32))
				arrValues = SPLIT(strText," ")
				fFoundVersion = CSng(Mid((TRIM(REPLACE(arrValues(2),Chr(34),""))),1,3))
				
				If CSng(JAVA_MIN_VERSION) <= fFoundVersion Then 
					If Instr(strText, "64") > 0 Then
						JRE_BITNESS_FOUND=64
					End If
					
					If (JAVA_BITNESS = JRE_BITNESS_FOUND) Then
						IS_VALID_JRE=1
					ElseIf ( JAVA_BITNESS = 0) Then
						IS_VALID_JRE=1
					Else
						' Error for incorrect Java bitness
						ErrorMessage = JAVA_BITNESS & " bit java not found."
						IS_VALID_JRE=0
					End If	
				Else 
						'Error for Minimum Java version not found
						ErrorMessage =  "Java " & JAVA_MIN_VERSION & " or greater is not found on your machine."
						IS_VALID_JRE=0
				End If					
			Loop	
	Else 
		ErrorMessage="Unable to find JRE in path."
	End If 

	VerifyJRE = IS_VALID_JRE
	
End Function

Function ReadIni( myFilePath, myKey )

    Const ForReading   = 1
    Const ForWriting   = 2
    Const ForAppending = 8

    Dim intEqualPos
    Dim objFSO, objIniFile
    Dim strFilePath, strKey, strLeftString, strLine 

    Set objFSO = CreateObject( "Scripting.FileSystemObject" )

    ReadIni     = ""
    strFilePath = Trim( myFilePath )  
    strKey      = Trim( myKey )

    If objFSO.FileExists( strFilePath ) Then
        Set objIniFile = objFSO.OpenTextFile( strFilePath, ForReading, False )
        Do While objIniFile.AtEndOfStream = False
            strLine = Trim( objIniFile.ReadLine )
                ' Parse lines until the next section is reached
                Do While Left( strLine, 1 ) <> "["
                    ' Find position of equal sign in the line
                    intEqualPos = InStr( 1, strLine, "=", 1 )
                    If intEqualPos > 0 Then
                        strLeftString = Trim( Left( strLine, intEqualPos - 1 ) )
                        ' Check if item is found in the current line
                        If LCase( strLeftString ) = LCase( strKey ) Then
                            ReadIni = Trim( Mid( strLine, intEqualPos + 1 ) )
                            ' In case the item exists but value is blank
                            If ReadIni = "" Then
                                ReadIni = " "
                            End If
                            ' Abort loop when item is found
                            Exit Do
                        End If
                    End If

                    ' Abort if the end of the INI file is reached
                    If objIniFile.AtEndOfStream Then Exit Do

                    ' Continue with next line
                    strLine = Trim( objIniFile.ReadLine )
                Loop
        Loop
        objIniFile.Close
    Else
        WScript.Echo strFilePath & " doesn't exists. Exiting..."
        Wscript.Quit 1
    End If
End Function
