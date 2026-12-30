; NSIS installer for the onedir distribution.
; The same package is used for first install and updates.
!include "MUI2.nsh"
!include "LogicLib.nsh"

!ifndef PRODUCT_VERSION
  !define PRODUCT_VERSION "0.0.6"
!endif
!define MUI_ICON "..\ethno_corpus\favicon.ico"
!ifdef DEBUG_BUILD
  !define PRODUCT_NAME "Ethno Corpus Debug"
  !define APP_EXE "ethno_corpus_debug.exe"
  !ifndef DIST_DIR
    !define DIST_DIR "..\dist\debug\ethno_corpus_debug"
  !endif
  !define INSTALL_DIR "$LOCALAPPDATA\EthnoCorpusDebug"
  !define SETUP_NAME "EthnoCorpus-${PRODUCT_VERSION}-Debug-Setup.exe"
!else
  !define PRODUCT_NAME "Ethno Corpus"
  !define APP_EXE "ethno_corpus_release.exe"
  !ifndef DIST_DIR
    !define DIST_DIR "..\dist\release\ethno_corpus_release"
  !endif
  !define INSTALL_DIR "$LOCALAPPDATA\EthnoCorpus"
  !define SETUP_NAME "EthnoCorpus-${PRODUCT_VERSION}-Release-Setup.exe"
!endif

Name "${PRODUCT_NAME}"
OutFile "..\dist\${SETUP_NAME}"
InstallDir "${INSTALL_DIR}"
InstallDirRegKey HKCU "Software\EthnoCorpus" "InstallDir"
RequestExecutionLevel user
Unicode True

!define MUI_ABORTWARNING
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_LANGUAGE "Russian"

Function .onInit
  IfFileExists "${INSTALL_DIR}\${APP_EXE}" 0 first_install
    MessageBox MB_YESNO|MB_ICONINFORMATION \
      "Установлена предыдущая версия ${PRODUCT_NAME}. Обновить приложение сейчас?" \
      IDYES close_running
    Abort
  close_running:
    ; The confirmation above makes closing an active instance explicit.
    nsExec::ExecToLog 'taskkill /IM "${APP_EXE}" /T /F'
  first_install:
FunctionEnd

Section "Application" SecApplication
  SetShellVarContext current
  SetOutPath "${INSTALL_DIR}"
  ; Keep user data outside this directory, so updates cannot overwrite it.
  File /r "${DIST_DIR}\*"
  ; Application icon used by the installed shortcuts and available after install.
  File "..\ethno_corpus\favicon.ico"
  WriteRegStr HKCU "Software\EthnoCorpus" "InstallDir" "${INSTALL_DIR}"
  WriteUninstaller "${INSTALL_DIR}\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\Ethno Corpus"
  CreateShortCut "$SMPROGRAMS\Ethno Corpus\Ethno Corpus.lnk" \
    "${INSTALL_DIR}\${APP_EXE}" "${INSTALL_DIR}\favicon.ico"
  CreateShortCut "$DESKTOP\Ethno Corpus.lnk" "${INSTALL_DIR}\${APP_EXE}" \
    "${INSTALL_DIR}\favicon.ico"
SectionEnd

Function un.onInit
  SetShellVarContext current
FunctionEnd

Section "Uninstall"
  Delete "$DESKTOP\Ethno Corpus.lnk"
  Delete "$SMPROGRAMS\Ethno Corpus\Ethno Corpus.lnk"
  RMDir "$SMPROGRAMS\Ethno Corpus"
  RMDir /r "${INSTALL_DIR}"
  DeleteRegKey HKCU "Software\EthnoCorpus"
SectionEnd
